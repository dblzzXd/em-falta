package app.emfalta.tablet;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Liga o serviço quando o tablet é ligado, quando o app é atualizado e de tempos em tempos, caso o tablet tenha desligado o app. */
public class LigouReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) { Servico.liga(c); }
}
