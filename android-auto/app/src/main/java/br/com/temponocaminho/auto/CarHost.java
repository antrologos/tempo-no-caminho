package br.com.temponocaminho.auto;

import androidx.car.app.CarContext;
import androidx.car.app.HostException;
import androidx.car.app.Screen;
import androidx.car.app.ScreenManager;
import androidx.car.app.constraints.ConstraintManager;
import androidx.lifecycle.Lifecycle;

import java.util.function.IntSupplier;
import java.util.function.Supplier;

/** A conexão com a central pode cair entre um callback de GPS e o onStop. */
final class CarHost {
    private CarHost() {}

    static int paneLimit(CarContext car) {
        return paneLimit(() -> car.getCarService(ConstraintManager.class)
                .getContentLimit(ConstraintManager.CONTENT_LIMIT_TYPE_PANE));
    }

    static int paneLimit(IntSupplier read) {
        try {
            return Math.max(1, read.getAsInt());
        } catch (HostException | SecurityException unavailable) {
            return 4; // content_limit_pane da Car App Library 1.7
        }
    }

    static void send(Runnable operation) {
        try {
            operation.run();
        } catch (HostException | SecurityException unavailable) {
            // Não enfileire outra ação que pode chegar depois da reconexão.
        }
    }

    static void redraw(Screen screen) { send(screen::invalidate); }

    private static boolean active(Screen screen) {
        if (!screen.getLifecycle().getCurrentState().isAtLeast(Lifecycle.State.STARTED)) return false;
        ScreenManager stack = screen.getScreenManager();
        return stack.getStackSize() > 0 && stack.getTop() == screen;
    }

    static void open(Screen screen, Supplier<Screen> destination) {
        if (!active(screen)) return; // segundo toque ou evento de uma tela já fechada
        Screen next = destination.get();
        send(() -> screen.getScreenManager().push(next));
    }

    static void close(Screen screen) {
        if (active(screen)) send(screen::finish);
    }
}
