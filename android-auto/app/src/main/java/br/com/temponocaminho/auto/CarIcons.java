package br.com.temponocaminho.auto;

import android.content.Context;
import androidx.car.app.model.CarColor;
import androidx.car.app.model.CarIcon;
import androidx.core.graphics.drawable.IconCompat;
import java.util.Locale;

final class CarIcons {
    private CarIcons() {}

    static CarIcon status(Context context) {
        return icon(context, R.drawable.ic_status);
    }

    static CarIcon weather(Context context, String headline) {
        String text = headline.toLowerCase(Locale.ROOT);
        int id = R.drawable.ic_status;
        if (text.contains("trovoada") || text.contains("raio")) id = R.drawable.ic_storm;
        else if (text.contains("neblina") || text.contains("nevoeiro")) id = R.drawable.ic_fog;
        else if (text.contains("neve") || text.contains("gelo")) id = R.drawable.ic_snow;
        else if (text.contains("chuva") || text.contains("pancada") || text.contains("garoa")) id = R.drawable.ic_rain;
        else if (text.contains("nuv") || text.contains("nublado") || text.contains("encoberto")) id = R.drawable.ic_cloud;
        else if (text.contains("céu limpo")) id = R.drawable.ic_clear;
        return icon(context, id);
    }

    private static CarIcon icon(Context context, int id) {
        return new CarIcon.Builder(IconCompat.createWithResource(context, id))
                .setTint(CarColor.DEFAULT).build();
    }
}
