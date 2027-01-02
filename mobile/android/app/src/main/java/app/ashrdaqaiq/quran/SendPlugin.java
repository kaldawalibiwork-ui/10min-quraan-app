package app.ashrdaqaiq.quran;

import android.content.ClipData;
import android.content.Intent;
import android.net.Uri;
import android.util.Base64;
import androidx.core.content.FileProvider;
import com.getcapacitor.JSArray;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.io.File;
import java.io.FileOutputStream;
import java.util.ArrayList;
import org.json.JSONObject;

/** نافذة المشاركة: متصفح أندرويد الداخلي لا يفتحها، فتُفتح من هنا لبطاقات "علّمه" وللنص. */
@CapacitorPlugin(name = "Send")
public class SendPlugin extends Plugin {

    @PluginMethod
    public void share(PluginCall call) {
        try {
            File dir = new File(getContext().getCacheDir(), "cards");
            File[] old = dir.listFiles();
            if (old != null) for (File f : old) f.delete();
            dir.mkdirs();
            JSArray in = call.getArray("files", new JSArray());
            ArrayList<Uri> out = new ArrayList<>();
            for (int i = 0; i < Math.min(in.length(), 4); i++) {
                JSONObject o = in.getJSONObject(i);
                if (!o.getString("name").matches("[a-z0-9-]{1,40}\\.png")) throw new IllegalArgumentException("name");
                File f = new File(dir, o.getString("name"));
                try (FileOutputStream s = new FileOutputStream(f)) {
                    s.write(Base64.decode(o.getString("data"), Base64.DEFAULT));
                }
                out.add(FileProvider.getUriForFile(getContext(), getContext().getPackageName() + ".cards", f));
            }
            Intent i = new Intent(out.size() > 1 ? Intent.ACTION_SEND_MULTIPLE : Intent.ACTION_SEND);
            String text = call.getString("text");
            if (text != null) i.putExtra(Intent.EXTRA_TEXT, text);
            if (out.isEmpty()) {
                i.setType("text/plain");
            } else {
                i.setType("image/png");
                if (out.size() > 1) i.putParcelableArrayListExtra(Intent.EXTRA_STREAM, out);
                else i.putExtra(Intent.EXTRA_STREAM, out.get(0));
                ClipData c = ClipData.newRawUri("", out.get(0));
                for (Uri u : out.subList(1, out.size())) c.addItem(new ClipData.Item(u));
                i.setClipData(c);
                i.addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION);
            }
            getActivity().startActivity(Intent.createChooser(i, null));
            call.resolve();
        } catch (Exception e) {
            call.reject("failed", "failed");
        }
    }
}
