import XCTest

/// يشغّل التطبيق على محاكي آيفون ويلمس الشاشة كما يلمسها المستخدم.
final class AppUITests: XCTestCase {
    let app = XCUIApplication()
    var web: XCUIElement { app.webViews.firstMatch }

    override func setUp() { continueAfterFailure = false }

    func shot(_ name: String) {
        let a = XCTAttachment(screenshot: XCUIScreen.main.screenshot())
        a.name = name; a.lifetime = .keepAlways; add(a)
    }

    func button(_ part: String) -> XCUIElement {
        web.buttons.matching(NSPredicate(format: "label CONTAINS %@", part)).firstMatch
    }

    /// يسحب الصفحة كما يسحبها الإصبع حتى يظهر العنصر كاملًا فوق شريط التنقل
    func reveal(_ e: XCUIElement) {
        let h = app.frame.height
        for _ in 0..<14 where !e.exists || e.frame.maxY > h * 0.82 {
            app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.7))
                .press(forDuration: 0.05, thenDragTo: app.coordinate(withNormalizedOffset: CGVector(dx: 0.5, dy: 0.42)))
            usleep(600_000)
        }
    }

    /// الأزرار تظهر للاختبار قبل أن تنزاح شاشة البداية. وهي لون واحد، فصورتها أصغر بكثير من صورة الصفحة
    func pageVisible() {
        for _ in 0..<90 where XCUIScreen.main.screenshot().pngRepresentation.count < 400_000 { sleep(1) }
        XCTAssertGreaterThan(XCUIScreen.main.screenshot().pngRepresentation.count, 400_000, "بقيت شاشة البداية")
    }

    func tap(_ part: String, _ wait: TimeInterval = 20) {
        let b = button(part)
        if !b.waitForExistence(timeout: wait) { shot("missing"); XCTFail("لا يوجد زر: \(part)\n\(app.debugDescription.prefix(3000))") }
        b.tap()
    }

    func allow() {
        let sb = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        let ok = sb.alerts.buttons.matching(NSPredicate(format: "label IN %@", ["Allow While Using App", "السماح أثناء استخدام التطبيق", "Allow", "OK", "السماح", "سماح", "موافق", "حسنًا"])).firstMatch
        if ok.waitForExistence(timeout: 10) { ok.tap() }
    }

    func banner(_ part: String, _ wait: TimeInterval) -> Bool {
        let sb = XCUIApplication(bundleIdentifier: "com.apple.springboard")
        return sb.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", part)).firstMatch.waitForExistence(timeout: wait)
    }

    /// يضبط الوقت بعد دقيقتين: لا يصل شيء قبله، ثم يصل تذكير واحد لا ثلاثون
    func reminderArrivesOnce() {
        XCTAssertFalse(banner("عشر دقائق مع القرآن", 8), "وصل التذكير قبل موعده")
        XCTAssertFalse(banner("notifications", 1), "وصلت تذكيرات كثيرة دفعة واحدة")
        let field = web.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@ AND elementType != %lu", "وقت التذكير", XCUIElement.ElementType.staticText.rawValue)).firstMatch
        XCTAssertTrue(field.waitForExistence(timeout: 5), app.debugDescription)
        reveal(field); field.tap()
        let wheels = app.pickerWheels
        XCTAssertTrue(wheels.firstMatch.waitForExistence(timeout: 10), app.debugDescription)
        let f = DateFormatter(); f.locale = Locale(identifier: "en_US_POSIX")
        /* دقيقة من خانتين، لأن كتابة الآحاد في العجلة تختلف بين اللغات */
        var at = Date().addingTimeInterval(180)
        while Calendar.current.component(.minute, from: at) < 10 { at += 60 }
        /* ترتيب العجلات ينعكس مع العربية، فنعرف كل عجلة من قيمتها */
        for i in 0..<wheels.count {
            let w = wheels.element(boundBy: i), v = "\(w.value ?? "") \(w.label)"
            let latin = v.contains("AM") || v.contains("PM"), arabic = ["ص", "م"].contains(w.value as? String ?? w.label) || ["ص", "م"].contains(w.label)
            if latin || arabic {
                let pm = Calendar.current.component(.hour, from: at) >= 12
                w.adjust(toPickerWheelValue: latin ? (pm ? "PM" : "AM") : (pm ? "م" : "ص"))
                continue
            }
            f.dateFormat = v.contains("الساعة") || v.contains("clock") ? "h" : "mm"
            w.adjust(toPickerWheelValue: f.string(from: at))
        }
        shot("3b-time")
        web.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "لا يأتيك")).firstMatch.tap()
        XCTAssertTrue(wheels.firstMatch.waitForNonExistence(timeout: 5), "لم تُغلق عجلات الوقت")
        shot("3c-closed")
        XCTAssertTrue(banner("عشر دقائق مع القرآن", at.timeIntervalSinceNow + 60), "لم يصل التذكير في موعده")
        shot("3d-arrived")
        XCTAssertFalse(banner("notifications", 3), "وصل أكثر من تذكير")
        sleep(6)
        if !web.staticTexts["وقت التذكير"].exists { tap("الإعدادات") }
    }

    /// موقع الجهاز بإذن النظام الحقيقي، ثم المواقيت. والمحاكي بلا بوصلة، فيظهر الاتجاه مكتوبًا
    func testPrayer() {
        app.launch()
        XCTAssertTrue(web.buttons.matching(NSPredicate(format: "label CONTAINS %@ OR label CONTAINS %@ OR label CONTAINS %@", "ابدأ أول درس", "ابدأ الدرس", "أكمل الدرس")).firstMatch.waitForExistence(timeout: 60))
        pageVisible()
        if button("ابدأ أول درس").exists { tap("ابدأ أول درس") }
        tap("الصلاة")
        if button("حدّد موقعي").waitForExistence(timeout: 5) { tap("حدّد موقعي"); allow() }
        XCTAssertTrue(web.staticTexts.matching(NSPredicate(format: "label CONTAINS %@", "الصلاة القادمة")).firstMatch.waitForExistence(timeout: 40), app.debugDescription)
        sleep(1); shot("8-prayer")
    }

    /// اللمسة الأولى بعد كل فتح يجب أن تستجيب. نعد اللمسات حتى الاستجابة في خمس مرات فتح
    func testFirstTap() {
        continueAfterFailure = true
        var taps: [Int] = []
        for i in 0..<5 {
            app.launch()
            let label = i == 0 ? "ابدأ أول درس" : "الإعدادات", answer = i == 0 ? button("ابدأ الدرس") : web.buttons["تم"].firstMatch
            XCTAssertTrue(button(label).waitForExistence(timeout: 60)); pageVisible()
            var n = 0
            while n < 4 && !answer.exists { n += 1; button(label).tap(); _ = answer.waitForExistence(timeout: 8) }
            taps.append(answer.exists ? n : 99)
            app.terminate()
        }
        XCTAssertEqual(taps, [1, 1, 1, 1, 1], "عدد اللمسات حتى الاستجابة في كل فتح")
    }

    /// أول فتح بعد تثبيت جديد، والمحاكي يعمل منذ مدة: أول لمسة يجب أن تستجيب
    func testFreshTap() {
        /* المحاكي يبقي التقدم المحفوظ بعد حذف التطبيق، فنحجبه في هذا الفتح وحده */
        app.launchArguments += ["-CapacitorStorage.ashr-v1", "none"]
        app.launch()
        XCTAssertTrue(button("ابدأ أول درس").waitForExistence(timeout: 60), "ليست شاشة الترحيب، فالتجربة لا تصح"); pageVisible()
        button("ابدأ أول درس").tap()
        let first = button("ابدأ الدرس").waitForExistence(timeout: 10)
        shot("fresh-\(first ? "ok" : "lost")")
        XCTAssertTrue(first, "ضاعت أول لمسة بعد التثبيت")
    }

    func testJourney() {
        app.launch()
        XCTAssertTrue(web.waitForExistence(timeout: 60))
        /* الاختبار السابق فتح التطبيق، فنبدأ من أي الشاشتين */
        XCTAssertTrue(web.buttons.matching(NSPredicate(format: "label CONTAINS %@ OR label CONTAINS %@", "ابدأ أول درس", "ابدأ الدرس")).firstMatch.waitForExistence(timeout: 60))
        pageVisible(); shot("1-hello")
        if button("ابدأ أول درس").exists { tap("ابدأ أول درس") }
        XCTAssertTrue(button("ابدأ الدرس").waitForExistence(timeout: 15))
        shot("2-today")

        /* التذكير عبر إذن النظام الحقيقي */
        tap("الإعدادات")
        let box = web.switches.matching(NSPredicate(format: "label CONTAINS %@", "ذكّرني")).firstMatch
        let any = box.waitForExistence(timeout: 8) ? box : web.descendants(matching: .any).matching(NSPredicate(format: "label CONTAINS %@", "ذكّرني بالدرس")).firstMatch
        reveal(any); shot("2b-settings")
        any.tap(); allow()
        XCTAssertTrue(web.staticTexts["وقت التذكير"].waitForExistence(timeout: 15), app.debugDescription)
        shot("3-reminder")
        reminderArrivesOnce()
        let done = web.buttons["تم"].firstMatch
        reveal(done); done.tap()

        /* الدرس، ثم إغلاق التطبيق وفتحه: يجب أن يكمل من مكانه */
        tap("ابدأ الدرس")
        XCTAssertTrue(button("خروج").waitForExistence(timeout: 10))
        shot("4-lesson")
        tap("احفظ")
        let skip = button("تجاوز التدريب")
        XCTAssertTrue(skip.waitForExistence(timeout: 15))
        shot("4b-quiz")
        skip.tap()
        reveal(button("ابدأ التسجيل"))
        tap("ابدأ التسجيل"); allow()
        let stop = button("أوقف التسجيل")
        XCTAssertTrue(stop.waitForExistence(timeout: 15), "الميكروفون لا يعمل")
        sleep(1); stop.tap()
        XCTAssertTrue(button("سجّل من جديد").waitForExistence(timeout: 10))
        shot("5-recorded")
        app.terminate(); app.launch()
        XCTAssertTrue(button("أكمل الدرس").waitForExistence(timeout: 60), "ضاع التقدم بعد إعادة الفتح")
        pageVisible(); shot("6-resumed")
        for (i, t) in ["الدروس", "السور", "الصلاة", "علّمه", "رحلتي"].enumerated() { tap(t); sleep(1); shot("7-\(i)") }
    }
}
