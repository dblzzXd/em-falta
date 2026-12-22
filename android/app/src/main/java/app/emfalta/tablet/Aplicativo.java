package app.emfalta.tablet;

import android.app.Application;
import android.app.NotificationChannel;
import android.app.NotificationManager;
import android.util.Log;

import com.google.firebase.FirebaseApp;
import com.google.firebase.FirebaseOptions;

import org.json.JSONObject;

import java.io.InputStream;
import java.util.Scanner;

public class Aplicativo extends Application {
    static final String CANAL_LIGADO = "ligado", CANAL_AVISO = "aviso";

    @Override public void onCreate() {
        super.onCreate();
        NotificationManager nm = getSystemService(NotificationManager.class);
        nm.createNotificationChannel(new NotificationChannel(CANAL_LIGADO, "App ligado", NotificationManager.IMPORTANCE_MIN));
        nm.createNotificationChannel(new NotificationChannel(CANAL_AVISO, "Avisos do que acabou", NotificationManager.IMPORTANCE_HIGH));
        try (InputStream in = getAssets().open("firebase-config.json"); Scanner s = new Scanner(in, "UTF-8").useDelimiter("\\A")) {
            JSONObject c = new JSONObject(s.next());
            if (c.getString("apiKey").contains("COLE")) return; // sem os dados do Firebase a página avisa
            FirebaseApp.initializeApp(this, new FirebaseOptions.Builder()
                    .setApiKey(c.getString("apiKey")).setApplicationId(c.getString("appId")).setProjectId(c.getString("projectId")).build());
            Banco.liga(this);
        } catch (Exception e) {
            Log.e("EmFalta", "firebase-config.json", e);
        }
    }
}
