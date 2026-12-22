package app.emfalta.tablet;

import android.content.BroadcastReceiver;
import android.content.Context;
import android.content.Intent;

/** Liga o serviço quando o tablet é ligado ou o app é atualizado. */
public class LigouReceiver extends BroadcastReceiver {
    @Override public void onReceive(Context c, Intent i) { Servico.liga(c); }
}
