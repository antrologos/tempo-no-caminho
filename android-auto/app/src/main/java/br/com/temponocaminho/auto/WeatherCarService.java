package br.com.temponocaminho.auto;

import android.content.Intent;
import androidx.car.app.CarAppService;
import androidx.car.app.Screen;
import androidx.car.app.Session;
import androidx.car.app.SessionInfo;
import androidx.car.app.validation.HostValidator;

public final class WeatherCarService extends CarAppService {
    @Override public HostValidator createHostValidator() {
        return new HostValidator.Builder(this)
                .addAllowedHosts(androidx.car.app.R.array.hosts_allowlist_sample)
                .build();
    }

    @Override public Session onCreateSession(SessionInfo sessionInfo) {
        return new Session() {
            @Override public Screen onCreateScreen(Intent intent) {
                return new WeatherScreen(getCarContext());
            }
        };
    }
}
