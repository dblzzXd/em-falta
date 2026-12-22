package app.emfalta.tablet;

import android.content.Context;
import android.media.AudioAttributes;
import android.media.AudioFormat;
import android.media.AudioManager;
import android.media.AudioTrack;
import android.os.Handler;
import android.os.Looper;
import android.os.VibrationEffect;
import android.os.Vibrator;
import android.util.Log;

/** O mesmo toque do app (três notas), no volume de alarme, mais a vibração se o tablet tiver motor. */
final class Alerta {
    private static final int R = 44100;
    private Alerta() {}

    static short[] ondas() {
        double[] notas = {880, 880, 1175};
        double passo = .22, dura = .21;
        short[] x = new short[(int) (R * (passo * 2 + dura + .05)) * 2];
        int volta = x.length / 2;
        for (int v = 0; v < 2; v++) for (int n = 0; n < 3; n++) for (int i = 0; i < (int) (R * dura); i++) {
            double t = i / (double) R, vol = Math.min(1, t / .02) * Math.exp(-Math.max(0, t - .02) * 12);
            double onda = 2 / Math.PI * Math.asin(Math.sin(2 * Math.PI * notas[n] * t));
            x[v * volta + (int) (n * passo * R) + i] = (short) (onda * vol * 32000);
        }
        return x;
    }

    static void toca(Context c) {
        AudioTrack faixa = null;
        try {
            AudioManager am = c.getSystemService(AudioManager.class);
            am.setStreamVolume(AudioManager.STREAM_ALARM, am.getStreamMaxVolume(AudioManager.STREAM_ALARM), 0);
            short[] x = ondas();
            faixa = new AudioTrack.Builder()
                    .setAudioAttributes(new AudioAttributes.Builder().setUsage(AudioAttributes.USAGE_ALARM).setContentType(AudioAttributes.CONTENT_TYPE_SONIFICATION).build())
                    .setAudioFormat(new AudioFormat.Builder().setSampleRate(R).setEncoding(AudioFormat.ENCODING_PCM_16BIT).setChannelMask(AudioFormat.CHANNEL_OUT_MONO).build())
                    .setTransferMode(AudioTrack.MODE_STATIC).setBufferSizeInBytes(x.length * 2).build();
            faixa.write(x, 0, x.length);
            faixa.play();
            AudioTrack f = faixa;
            new Handler(Looper.getMainLooper()).postDelayed(f::release, 2500);
        } catch (Exception e) {
            Log.w("EmFalta", "som", e);
            if (faixa != null) faixa.release();
        }
        try {
            Vibrator v = c.getSystemService(Vibrator.class);
            if (v != null && v.hasVibrator()) v.vibrate(VibrationEffect.createWaveform(new long[]{0, 400, 150, 400, 150, 800}, -1));
        } catch (Exception e) {
            Log.w("EmFalta", "vibrar", e);
        }
    }
}
