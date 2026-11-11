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
};

QTEST_GUILESS_MAIN(TstStartupPin)
#include "tst_startup_pin.moc"
