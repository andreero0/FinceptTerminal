#pragma once

#include <QString>

#include <utility>

namespace fincept::auth {

inline constexpr const char* kRequireStartupPin = "security.require_pin_on_startup";
// Only an explicit opt-out is accepted. Missing, corrupt or unreadable settings
// preserve the existing PIN requirement.
inline bool startup_pin_required(const QString& value, bool read_ok = true) {
    return !read_ok || value != QLatin1String("false");
}

// Process-wide local gate policy, independent of widgets, network and storage.
// The startup exception can be consumed once, after a saved session has been
// validated online. A subsequent login, lock or preference change cannot rearm it.
class StartupPinPolicy {
  public:
    void begin_restore(bool saved_session) {
        if (phase_ == Phase::Fresh)
            phase_ = saved_session ? Phase::Waiting : Phase::Closed;
    }
    void finish_restore(bool verified) {
        if (phase_ == Phase::Waiting)
            phase_ = verified ? Phase::Eligible : Phase::Closed;
        if (phase_ == Phase::Closed)
            startup_lock_held_ = false;
    }
    bool consume(bool authenticated, bool loading, bool has_pin, bool locked_out,
                 bool require_pin, bool active_lock) {
        // A real PIN unlock may be restoring sibling windows before the old
        // process-wide lock flag drops. Observing that flag is not a NEW lock
        // request and must not revoke an already-established local unlock.
        if (phase_ == Phase::Closed)
            return false;
        // The only lock is the start-up lock this policy holds (see
        // hold_startup_lock): it is not a lock request and may be released.
        if (active_lock && !startup_lock_held_) {
            require_unlock();
            return false;
        }
        if (loading || phase_ == Phase::Waiting)
            return false;
        if (phase_ != Phase::Eligible)
            return false;
        phase_ = Phase::Closed;
        startup_lock_held_ = false;
        if (!authenticated || !has_pin || locked_out || require_pin)
            return false;
        local_unlocked_ = true;
        return true;
    }
    void cancel_startup() {
        phase_ = Phase::Closed;
        startup_lock_held_ = false;
        swallow_lock_flip_ = false;
    }
    void require_unlock() { cancel_startup(); local_unlocked_ = false; }

    // Research build. 4.5.3 starts the terminal locked whenever a PIN and a saved
    // session exist (main.cpp), and every lock flip revokes the exception above,
    // so the opt-out could never apply. With the opt-out set, main.cpp holds that
    // start-up lock here first: its own flip is not treated as a lock request, and
    // consume() may release it once the saved session is verified. Any other lock
    // (manual, idle, minimize, sign-in, a second flip) still revokes for good.
    void hold_startup_lock() {
        if (phase_ == Phase::Closed)
            return;
        startup_lock_held_ = true;
        swallow_lock_flip_ = true;
    }
    // Call when terminal_locked_changed(true) arrives. `reassert` = re-sent for a
    // lock already up (InactivityGuard::reassert_lock, e.g. the first window
    // showing during validation): while the start-up lock is held that is the
    // same lock, not a new request.
    void observe_terminal_lock(bool reassert = false) {
        if (reassert && startup_lock_held_)
            return;
        if (std::exchange(swallow_lock_flip_, false))
            return;
        require_unlock();
    }
    // Call right after raising the start-up lock, flip or not.
    void end_startup_lock_flip() { swallow_lock_flip_ = false; }
    bool startup_lock_held() const { return startup_lock_held_; }
    void pin_verified() {
        phase_ = Phase::Closed;
        startup_lock_held_ = false;
        local_unlocked_ = true;
    }
    bool local_unlocked() const { return local_unlocked_; }

  private:
    enum class Phase { Fresh, Waiting, Eligible, Closed };
    Phase phase_ = Phase::Fresh;
    bool local_unlocked_ = false;
    bool startup_lock_held_ = false;
    bool swallow_lock_flip_ = false;
};
} // namespace fincept::auth
