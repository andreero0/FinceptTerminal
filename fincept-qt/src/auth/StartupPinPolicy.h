#pragma once

#include <QString>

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
    }
    bool consume(bool authenticated, bool loading, bool has_pin, bool locked_out,
                 bool require_pin, bool active_lock) {
        // A real PIN unlock may be restoring sibling windows before the old
        // process-wide lock flag drops. Observing that flag is not a NEW lock
        // request and must not revoke an already-established local unlock.
        if (phase_ == Phase::Closed)
            return false;
        if (active_lock) {
            require_unlock();
            return false;
        }
        if (loading || phase_ == Phase::Waiting)
            return false;
        if (phase_ != Phase::Eligible)
            return false;
        phase_ = Phase::Closed;
        if (!authenticated || !has_pin || locked_out || require_pin)
            return false;
        local_unlocked_ = true;
        return true;
    }
    void cancel_startup() { phase_ = Phase::Closed; }
    void require_unlock() { cancel_startup(); local_unlocked_ = false; }
    void pin_verified() { phase_ = Phase::Closed; local_unlocked_ = true; }
    bool local_unlocked() const { return local_unlocked_; }

  private:
    enum class Phase { Fresh, Waiting, Eligible, Closed };
    Phase phase_ = Phase::Fresh;
    bool local_unlocked_ = false;
};
} // namespace fincept::auth
