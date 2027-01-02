package app.ashrdaqaiq.quran;

import android.Manifest;
import android.annotation.SuppressLint;
import android.content.Context;
import android.hardware.GeomagneticField;
import android.hardware.Sensor;
import android.hardware.SensorEvent;
import android.hardware.SensorEventListener;
import android.hardware.SensorManager;
import android.location.Location;
import android.location.LocationManager;
import android.os.Build;
import android.os.CancellationSignal;
import android.os.Handler;
import android.os.Looper;
import android.view.HapticFeedbackConstants;
import android.view.Surface;
import androidx.core.content.ContextCompat;
import androidx.core.location.LocationManagerCompat;
import com.getcapacitor.JSObject;
import com.getcapacitor.PermissionState;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import com.getcapacitor.annotation.Permission;
import com.getcapacitor.annotation.PermissionCallback;
import java.util.List;

/** الموقع التقريبي واتجاه الجوال لمواقيت الصلاة والقبلة. لا يخرج الموقع من الجهاز. */
@CapacitorPlugin(name = "Geo", permissions = @Permission(alias = "loc", strings = { Manifest.permission.ACCESS_COARSE_LOCATION }))
public class GeoPlugin extends Plugin implements SensorEventListener {

    private final Handler main = new Handler(Looper.getMainLooper());
    private final float[] matrix = new float[9], turned = new float[9], angles = new float[3];
    private SensorManager sensors;
    private Sensor rotation, magnet;
    private boolean on;
    private float declination;
    private double sent = 1000;
    private int accuracy = 15, sentAccuracy;

    @Override
    public void load() {
        sensors = (SensorManager) getContext().getSystemService(Context.SENSOR_SERVICE);
        rotation = sensors.getDefaultSensor(Sensor.TYPE_ROTATION_VECTOR);
        magnet = sensors.getDefaultSensor(Sensor.TYPE_MAGNETIC_FIELD);
    }

    private boolean compass() {
        return rotation != null && magnet != null;
    }

    @PluginMethod
    public void status(PluginCall call) {
        PermissionState s = getPermissionState("loc");
        call.resolve(new JSObject()
            .put("state", s == PermissionState.GRANTED ? "granted" : s == PermissionState.DENIED ? "denied" : "prompt")
            .put("compass", compass()));
    }

    @PluginMethod
    public void locate(PluginCall call) {
        if (getPermissionState("loc") == PermissionState.GRANTED) find(call);
        else requestPermissionForAlias("loc", call, "answered");
    }

    @PermissionCallback
    private void answered(PluginCall call) {
        if (getPermissionState("loc") == PermissionState.GRANTED) find(call);
        else call.reject("denied", "denied");
    }

    /** موضع حديث إن وُجد، وإلا سألنا المصادر المتاحة معًا وأخذنا أول جواب. */
    @SuppressLint("MissingPermission")
    private void find(PluginCall call) {
        LocationManager lm = (LocationManager) getContext().getSystemService(Context.LOCATION_SERVICE);
        List<String> from = lm.getProviders(true);
        Location last = null;
        for (String p : from) {
            try {
                Location l = lm.getLastKnownLocation(p);
                if (l != null && (last == null || l.getTime() > last.getTime())) last = l;
            } catch (SecurityException e) {
                // هذا المصدر يطلب الموقع الدقيق، ولا نطلبه
            }
        }
        if (last != null && System.currentTimeMillis() - last.getTime() < 600_000) {
            send(call, last);
            return;
        }
        CancellationSignal stop = new CancellationSignal();
        Location old = last;
        boolean[] answered = new boolean[1];
        for (String p : from) {
            try {
                LocationManagerCompat.getCurrentLocation(lm, p, stop, ContextCompat.getMainExecutor(getContext()), l -> {
                    if (l == null || answered[0]) return;
                    answered[0] = true;
                    send(call, l);
                    stop.cancel();
                });
            } catch (SecurityException e) {
                // كذلك
            }
        }
        main.postDelayed(() -> {
            if (answered[0]) return;
            answered[0] = true;
            stop.cancel();
            if (old != null) send(call, old);
            else call.reject("failed", "failed");
        }, 15_000);
    }

    private void send(PluginCall call, Location l) {
        call.resolve(new JSObject().put("lat", l.getLatitude()).put("lon", l.getLongitude()).put("acc", l.getAccuracy()));
    }

    /** الصفحة ترسل موضعها لتصحيح الفرق بين الشمال المغناطيسي والشمال الحقيقي. */
    @PluginMethod
    public void startHeading(PluginCall call) {
        if (!compass()) {
            call.reject("unavailable", "unavailable");
            return;
        }
        Double lat = call.getDouble("lat"), lon = call.getDouble("lon");
        declination = lat == null || lon == null ? 0
            : new GeomagneticField(lat.floatValue(), lon.floatValue(), 0, System.currentTimeMillis()).getDeclination();
        on = true;
        listen();
        call.resolve();
    }

    @PluginMethod
    public void stopHeading(PluginCall call) {
        on = false;
        sensors.unregisterListener(this);
        call.resolve();
    }

    @PluginMethod
    public void tap(PluginCall call) {
        main.post(() -> getBridge().getWebView().performHapticFeedback(
            Build.VERSION.SDK_INT >= 30 ? HapticFeedbackConstants.CONFIRM : HapticFeedbackConstants.KEYBOARD_TAP));
        call.resolve();
    }

    private void listen() {
        sensors.unregisterListener(this);
        sent = 1000;
        sensors.registerListener(this, rotation, SensorManager.SENSOR_DELAY_UI);
        sensors.registerListener(this, magnet, SensorManager.SENSOR_DELAY_UI);
    }

    @Override
    protected void handleOnPause() {
        sensors.unregisterListener(this);
    }

    @Override
    protected void handleOnResume() {
        if (on) listen();
    }

    @Override
    @SuppressWarnings("deprecation")
    public void onSensorChanged(SensorEvent e) {
        if (!on || e.sensor.getType() != Sensor.TYPE_ROTATION_VECTOR) return;
        SensorManager.getRotationMatrixFromVector(matrix, e.values);
        int x = SensorManager.AXIS_X, y = SensorManager.AXIS_Y;
        switch (getActivity().getWindowManager().getDefaultDisplay().getRotation()) {
            case Surface.ROTATION_90: x = SensorManager.AXIS_Y; y = SensorManager.AXIS_MINUS_X; break;
            case Surface.ROTATION_180: x = SensorManager.AXIS_MINUS_X; y = SensorManager.AXIS_MINUS_Y; break;
            case Surface.ROTATION_270: x = SensorManager.AXIS_MINUS_Y; y = SensorManager.AXIS_X; break;
            default: break;
        }
        SensorManager.remapCoordinateSystem(matrix, x, y, turned);
        double deg = (Math.toDegrees(SensorManager.getOrientation(turned, angles)[0]) + declination + 720) % 360;
        double moved = Math.abs((deg - sent + 540) % 360 - 180);
        if (moved < 1 && accuracy == sentAccuracy) return;
        sent = deg;
        sentAccuracy = accuracy;
        notifyListeners("heading", new JSObject().put("deg", deg).put("isTrue", true).put("acc", accuracy));
    }

    /** دقة البوصلة من حساس المغناطيس نفسه. الضعيفة تطلب من القارئ أن يحرّك جواله. */
    @Override
    public void onAccuracyChanged(Sensor s, int a) {
        if (s.getType() != Sensor.TYPE_MAGNETIC_FIELD) return;
        accuracy = a >= SensorManager.SENSOR_STATUS_ACCURACY_HIGH ? 5
            : a == SensorManager.SENSOR_STATUS_ACCURACY_MEDIUM ? 15
            : a == SensorManager.SENSOR_STATUS_ACCURACY_LOW ? 30 : -1;
    }
}
