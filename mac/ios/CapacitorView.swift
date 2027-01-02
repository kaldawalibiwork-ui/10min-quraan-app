import SwiftUI
import Capacitor
import CoreLocation

public struct CapacitorView: UIViewControllerRepresentable {
    public func makeUIViewController(context: Context) -> CAPBridgeViewController {
        AppViewController()
    }

    public func updateUIViewController(_ vc: CAPBridgeViewController, context: Context) {}
}

/// شاشة التطبيق: تسجّل إضافة الموقع، وتمنع تكبير الصفحة بالضغط المزدوج أو بإصبعين.
final class AppViewController: CAPBridgeViewController {
    private var zoomWatch: NSKeyValueObservation?

    override func capacitorDidLoad() {
        bridge?.registerPluginInstance(GeoPlugin())
        webView?.allowsLinkPreview = false
        lockZoom()
        // المتصفح يعيد ضبط حدود التكبير مع كل تحميل، فنعيد القفل كلما تغيّرت
        zoomWatch = webView?.scrollView.observe(\.maximumZoomScale, options: [.new]) { [weak self] scroll, _ in
            if scroll.maximumZoomScale != 1 { self?.lockZoom() }
        }
    }

    override func viewDidAppear(_ animated: Bool) {
        super.viewDidAppear(animated)
        lockZoom()
    }

    private func lockZoom() {
        guard let scroll = webView?.scrollView else { return }
        scroll.minimumZoomScale = 1
        scroll.maximumZoomScale = 1
        scroll.bouncesZoom = false
        scroll.pinchGestureRecognizer?.isEnabled = false
        if scroll.zoomScale != 1 { scroll.setZoomScale(1, animated: false) }
    }
}

/// الموقع واتجاه الجهاز لمواقيت الصلاة والقبلة. لا يخرج الموقع من الجهاز.
final class GeoPlugin: CAPPlugin, CAPBridgedPlugin, CLLocationManagerDelegate {
    let identifier = "GeoPlugin"
    let jsName = "Geo"
    let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "status", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "locate", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "startHeading", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "stopHeading", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "tap", returnType: CAPPluginReturnPromise)
    ]

    private let manager = CLLocationManager()
    private let haptic = UINotificationFeedbackGenerator()
    private var waiting: [CAPPluginCall] = []
    private var headingOn = false

    override func load() {
        DispatchQueue.main.async {
            self.manager.delegate = self
            self.manager.desiredAccuracy = kCLLocationAccuracyHundredMeters
            self.manager.headingFilter = 1
        }
    }

    private var state: String {
        switch manager.authorizationStatus {
        case .authorizedAlways, .authorizedWhenInUse: return "granted"
        case .notDetermined: return "prompt"
        default: return "denied"
        }
    }

    @objc func status(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            call.resolve(["state": self.state, "compass": CLLocationManager.headingAvailable()])
        }
    }

    @objc func locate(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            switch self.state {
            case "denied":
                call.reject("denied", "denied")
            case "prompt":
                self.waiting.append(call)
                self.manager.requestWhenInUseAuthorization()
            default:
                self.waiting.append(call)
                self.manager.requestLocation()
            }
        }
    }

    @objc func startHeading(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            guard CLLocationManager.headingAvailable() else { return call.reject("unavailable", "unavailable") }
            self.headingOn = true
            self.orient()
            // الشمال الحقيقي يحتاج موقعًا حديثًا
            if self.state == "granted" { self.manager.startUpdatingLocation() }
            self.manager.startUpdatingHeading()
            call.resolve()
        }
    }

    @objc func stopHeading(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            self.headingOn = false
            self.manager.stopUpdatingHeading()
            self.manager.stopUpdatingLocation()
            call.resolve()
        }
    }

    @objc func tap(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            self.haptic.notificationOccurred(.success)
            call.resolve()
        }
    }

    private func orient() {
        switch bridge?.viewController?.view.window?.windowScene?.interfaceOrientation {
        case .landscapeLeft: manager.headingOrientation = .landscapeRight
        case .landscapeRight: manager.headingOrientation = .landscapeLeft
        case .portraitUpsideDown: manager.headingOrientation = .portraitUpsideDown
        default: manager.headingOrientation = .portrait
        }
    }

    func locationManagerDidChangeAuthorization(_ manager: CLLocationManager) {
        guard !waiting.isEmpty else { return }
        if state == "granted" {
            manager.requestLocation()
        } else if state == "denied" {
            waiting.forEach { $0.reject("denied", "denied") }
            waiting = []
        }
    }

    func locationManager(_ manager: CLLocationManager, didUpdateLocations locations: [CLLocation]) {
        guard let l = locations.last, l.horizontalAccuracy >= 0 else { return }
        waiting.forEach {
            $0.resolve(["lat": l.coordinate.latitude, "lon": l.coordinate.longitude, "acc": l.horizontalAccuracy])
        }
        waiting = []
    }

    func locationManager(_ manager: CLLocationManager, didFailWithError error: Error) {
        if (error as? CLError)?.code == .locationUnknown { return }
        waiting.forEach { $0.reject("failed", "failed") }
        waiting = []
    }

    func locationManager(_ manager: CLLocationManager, didUpdateHeading h: CLHeading) {
        guard headingOn else { return }
        orient()
        notifyListeners("heading", data: [
            "deg": h.trueHeading >= 0 ? h.trueHeading : h.magneticHeading,
            "isTrue": h.trueHeading >= 0,
            "acc": h.headingAccuracy
        ])
    }

    func locationManagerShouldDisplayHeadingCalibration(_ manager: CLLocationManager) -> Bool { headingOn }
}
