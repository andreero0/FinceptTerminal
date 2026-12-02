#include "auth/StartupPinPolicy.h"

#include <QTest>

using fincept::auth::StartupPinPolicy;
using fincept::auth::startup_pin_required;

class TstStartupPin : public QObject {
    Q_OBJECT
  private slots:
    void only_explicit_false_opts_out_data() {
        QTest::addColumn<QString>("stored");
        QTest::addColumn<bool>("read_ok");
        QTest::addColumn<bool>("required");
        QTest::newRow("unset") << QString() << true << true;
        QTest::newRow("on") << QString("true") << true << true;
        QTest::newRow("off") << QString("false") << true << false;
        QTest::newRow("read-failed") << QString("false") << false << true;
        QTest::newRow("malformed") << QString("FALSE") << true << true;
        QTest::newRow("padded") << QString(" false ") << true << true;
        QTest::newRow("number") << QString("0") << true << true;
    }
    void only_explicit_false_opts_out() {
        QFETCH(QString, stored);
        QFETCH(bool, read_ok);
        QFETCH(bool, required);
        QCOMPARE(startup_pin_required(stored, read_ok), required);
    }
    void delayed_auth_waits_for_success_and_full_completion() {
        StartupPinPolicy p;
        p.begin_restore(true);
        QVERIFY(!p.local_unlocked());
        QVERIFY(!p.consume(false, true, true, false, false, false));
        QVERIFY(!p.consume(true, true, true, false, false, false));
        p.finish_restore(true); // profile succeeded, subscription still loading
        QVERIFY(!p.consume(true, true, true, false, false, false));
        QVERIFY(p.consume(true, false, true, false, false, false));
        QVERIFY(p.local_unlocked());
        QVERIFY(!p.consume(true, false, true, false, false, false)); // one consumer
        QVERIFY(p.local_unlocked()); // additional windows mirror, never consume
    }
    void fast_validation_does_not_mean_already_unlocked() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.finish_restore(true); // finished before the first window was created
        QVERIFY(!p.local_unlocked());
        QVERIFY(!p.consume(true, false, true, false, true, false));
        QVERIFY(!p.local_unlocked());
        p.pin_verified();
        QVERIFY(p.local_unlocked());
    }
    void offline_or_rejected_restore_keeps_pin_data() {
        QTest::addColumn<bool>("authenticated");
        QTest::newRow("offline-cache-authenticated") << true;
        QTest::newRow("rejected-session") << false;
    }
    void offline_or_rejected_restore_keeps_pin() {
        QFETCH(bool, authenticated);
        StartupPinPolicy p;
        p.begin_restore(true);
        p.finish_restore(false);
        QVERIFY(!p.consume(authenticated, false, true, false, false, false));
        p.finish_restore(true); // a later focus refresh cannot reopen the gate
        QVERIFY(!p.consume(true, false, true, false, false, false));
        QVERIFY(!p.local_unlocked());
    }
    void missing_session_and_new_sign_in_never_opt_out() {
        StartupPinPolicy p;
        p.begin_restore(false);
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, false, false));
        p.begin_restore(true); // cannot reinitialize after a later login
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, false, false));
    }
    void denied_startup_cannot_be_retried_data() {
        QTest::addColumn<bool>("authenticated");
        QTest::addColumn<bool>("has_pin");
        QTest::addColumn<bool>("blocked");
        QTest::addColumn<bool>("required");
        QTest::newRow("signed-out") << false << true << false << false;
        QTest::newRow("first-pin-setup") << true << false << false << false;
        QTest::newRow("timed-or-exhausted-lockout") << true << true << true << false;
        QTest::newRow("preference-on") << true << true << false << true;
    }
    void denied_startup_cannot_be_retried() {
        QFETCH(bool, authenticated);
        QFETCH(bool, has_pin);
        QFETCH(bool, blocked);
        QFETCH(bool, required);
        StartupPinPolicy p;
        p.begin_restore(true);
        p.finish_restore(true);
        QVERIFY(!p.consume(authenticated, false, has_pin, blocked, required, false));
        QVERIFY(!p.consume(true, false, true, false, false, false));
        QVERIFY(!p.local_unlocked());
    }
    void manual_idle_minimize_locks_win_at_each_stage_data() {
        QTest::addColumn<int>("stage");
        QTest::newRow("before-validation") << 0;
        QTest::newRow("after-profile-before-subscription") << 1;
        QTest::newRow("after-startup-open") << 2;
    }
    void manual_idle_minimize_locks_win_at_each_stage() {
        QFETCH(int, stage);
        StartupPinPolicy p;
        p.begin_restore(true);
        if (stage >= 1) p.finish_restore(true);
        if (stage == 2) QVERIFY(p.consume(true, false, true, false, false, false));
        p.require_unlock(); // same process-wide event for each explicit lock cause
        p.finish_restore(true); // delayed startup callback cannot undo the lock
        QVERIFY(!p.consume(true, false, true, false, false, false));
        QVERIFY(!p.local_unlocked());
        p.pin_verified();
        QVERIFY(p.local_unlocked());
        p.require_unlock();
        QVERIFY(!p.local_unlocked());
        QVERIFY(!p.consume(true, false, true, false, false, false));
    }
    void active_lock_in_another_window_prevents_skip() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, false, true));
        QVERIFY(!p.local_unlocked());
        QVERIFY(!p.consume(true, false, true, false, false, false));
    }
    void logout_and_delayed_validation_do_not_rearm() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.require_unlock(); // logout or explicit new login
        p.finish_restore(true); // old request finally returns
        QVERIFY(!p.consume(true, false, true, false, false, false));
        QVERIFY(!p.local_unlocked());
    }
    void recovery_cancels_startup_without_locking_existing_session() {
        StartupPinPolicy pending;
        pending.begin_restore(true);
        pending.cancel_startup();
        pending.finish_restore(true);
        QVERIFY(!pending.consume(true, false, true, false, false, false));
        StartupPinPolicy unlocked;
        unlocked.pin_verified();
        unlocked.cancel_startup();
        QVERIFY(unlocked.local_unlocked());
    }
    void sibling_during_pin_unlock_cannot_revoke_verified_gate() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, true, false));
        p.pin_verified();
        // Window restoration runs before the originator drops its OLD lock
        // flag. A sibling observes it without issuing a new lock request.
        QVERIFY(!p.consume(true, false, true, false, false, true));
        QVERIFY(p.local_unlocked());
        p.require_unlock(); // an actual new request still wins immediately
        QVERIFY(!p.local_unlocked());
    }
    // Research build: 4.5.3 starts locked whenever a PIN and a saved session exist
    // (main.cpp). With the opt-out set, that start-up lock is held as releasable:
    // the verified saved session may still open the terminal, as it did in 4.5.1.
    void opt_out_releases_its_own_startup_lock() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.hold_startup_lock();
        p.observe_terminal_lock(); // the start-up lock's own flip
        p.end_startup_lock_flip();
        QVERIFY(!p.consume(true, true, true, false, false, true)); // still validating
        p.finish_restore(true);
        QVERIFY(p.consume(true, false, true, false, false, true)); // window shows the start-up lock
        QVERIFY(p.local_unlocked());
        QVERIFY(!p.consume(true, false, true, false, false, true)); // one consumer
    }
    void plain_startup_lock_keeps_upstream_behaviour() {
        StartupPinPolicy p; // opt-out unset: main.cpp locks without holding
        p.begin_restore(true);
        p.observe_terminal_lock();
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, false, true));
        QVERIFY(!p.consume(true, false, true, false, false, false));
        QVERIFY(!p.local_unlocked());
    }
    void held_startup_lock_still_honours_preference_and_pin_state_data() {
        QTest::addColumn<bool>("authenticated");
        QTest::addColumn<bool>("has_pin");
        QTest::addColumn<bool>("blocked");
        QTest::addColumn<bool>("required");
        QTest::addColumn<bool>("verified");
        QTest::newRow("preference-on") << true << true << false << true << true;
        QTest::newRow("no-pin") << true << false << false << false << true;
        QTest::newRow("locked-out") << true << true << true << false << true;
        QTest::newRow("signed-out") << false << true << false << false << true;
        QTest::newRow("validation-failed") << true << true << false << false << false;
    }
    void held_startup_lock_still_honours_preference_and_pin_state() {
        QFETCH(bool, authenticated);
        QFETCH(bool, has_pin);
        QFETCH(bool, blocked);
        QFETCH(bool, required);
        QFETCH(bool, verified);
        StartupPinPolicy p;
        p.begin_restore(true);
        p.hold_startup_lock();
        p.observe_terminal_lock();
        p.end_startup_lock_flip();
        p.finish_restore(verified);
        QVERIFY(!p.consume(authenticated, false, has_pin, blocked, required, true));
        QVERIFY(!p.consume(true, false, true, false, false, true));
        QVERIFY(!p.local_unlocked());
    }
    void explicit_lock_after_held_startup_lock_wins() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.hold_startup_lock();
        p.observe_terminal_lock();
        p.end_startup_lock_flip();
        p.require_unlock(); // manual / idle / minimize lock request
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, false, true));
        QVERIFY(!p.local_unlocked());
    }
    void only_the_startup_flip_is_swallowed() {
        StartupPinPolicy twice;
        twice.begin_restore(true);
        twice.hold_startup_lock();
        twice.observe_terminal_lock();
        twice.observe_terminal_lock(); // a second, real lock flip
        twice.finish_restore(true);
        QVERIFY(!twice.consume(true, false, true, false, false, true));
        StartupPinPolicy no_flip; // flag was already set: nothing flipped
        no_flip.begin_restore(true);
        no_flip.hold_startup_lock();
        no_flip.end_startup_lock_flip();
        no_flip.observe_terminal_lock(); // the next flip is a real lock
        no_flip.finish_restore(true);
        QVERIFY(!no_flip.consume(true, false, true, false, false, true));
    }
    void hold_after_startup_closed_does_nothing() {
        StartupPinPolicy p;
        p.begin_restore(false); // no saved session
        p.hold_startup_lock();
        p.observe_terminal_lock();
        p.end_startup_lock_flip();
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, false, true));
    }
    void reassert_keeps_held_startup_lock_releasable() {
        // LockOverlayController re-emits the lock (reassert_lock) when the first
        // window shows during validation: not a new lock request.
        StartupPinPolicy p;
        p.begin_restore(true);
        p.hold_startup_lock();
        p.observe_terminal_lock();
        p.end_startup_lock_flip();
        p.observe_terminal_lock(true); // reassert
        p.observe_terminal_lock(true);
        p.finish_restore(true);
        QVERIFY(p.consume(true, false, true, false, false, true));
        QVERIFY(p.local_unlocked());
    }
    void reassert_without_hold_keeps_upstream_revoke() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.finish_restore(true);
        p.observe_terminal_lock(true);
        QVERIFY(!p.consume(true, false, true, false, false, false));
    }
    void reassert_after_startup_closed_cannot_rearm() {
        StartupPinPolicy p;
        p.begin_restore(true);
        p.hold_startup_lock();
        p.observe_terminal_lock();
        p.end_startup_lock_flip();
        p.require_unlock(); // manual lock
        p.observe_terminal_lock(true);
        p.finish_restore(true);
        QVERIFY(!p.consume(true, false, true, false, false, true));
    }
    void hold_ends_with_pin_unlock_or_failed_validation() {
        StartupPinPolicy typed; // user typed the PIN while the hold was up
        typed.begin_restore(true);
        typed.hold_startup_lock();
        typed.observe_terminal_lock();
        typed.end_startup_lock_flip();
        typed.pin_verified();
        QVERIFY(!typed.startup_lock_held());
        typed.observe_terminal_lock(true); // a later reassert revokes as upstream
        QVERIFY(!typed.local_unlocked());
        StartupPinPolicy failed;
        failed.begin_restore(true);
        failed.hold_startup_lock();
        failed.observe_terminal_lock();
        failed.end_startup_lock_flip();
        failed.finish_restore(false);
        QVERIFY(!failed.startup_lock_held());
    }
};

QTEST_GUILESS_MAIN(TstStartupPin)
#include "tst_startup_pin.moc"
