// Exercises the actual singleton/type and production MCP dispatch without network/provider access.
#include "services/equity/EquityResearchService.h"
#include "mcp/AsyncDispatch.h"

#include <QCoreApplication>
#include <QElapsedTimer>
#include <QSemaphore>
#include <QThreadPool>
#include <QtTest>

#include <array>
#include <atomic>
#include <memory>
#include <stdexcept>

using fincept::services::equity::EquityResearchService;

// The lifecycle's debounce connection names this transport method. It must never
// execute here; only synthetic data signals are used to test thread delivery.
void EquityResearchService::search_symbols(const QString&) {
    QFAIL("The lifecycle test must not invoke a data provider");
}

class EquityServiceThreadTest : public QObject {
    Q_OBJECT
  private slots:
    void concurrent_cold_access_and_callback_delivery() {
        QThreadPool pool;
        pool.setMaxThreadCount(2);
        pool.setExpiryTimeout(-1);
        QSemaphore entered;
        QSemaphore go;
        std::atomic<int> initialized{0};
        std::array<EquityResearchService*, 2> services{};
        for (int i = 0; i < 2; ++i) {
            pool.start([&, i] {
                entered.release();
                go.acquire();
                services[i] = &EquityResearchService::instance();
                initialized.fetch_add(1);
            });
        }
        QTRY_COMPARE_WITH_TIMEOUT(entered.available(), 2, 1000);
        go.release(2);
        // QTRY processes the application's real event loop while cold pool calls initialize.
        QTRY_COMPARE_WITH_TIMEOUT(initialized.load(), 2, 2000);
        QCOMPARE(services[0], services[1]);
        QCOMPARE(services[0]->thread(), QCoreApplication::instance()->thread());
        const auto timers = services[0]->findChildren<QTimer*>();
        QVERIFY(!timers.isEmpty());
        for (const auto* timer : timers)
            QCOMPARE(timer->thread(), QCoreApplication::instance()->thread());
        verify_dispatch(services[0], pool);
        QVERIFY(pool.waitForDone(1000));
    }

    void warm_main_and_pool_access_preserve_owner() {
        auto* service = &EquityResearchService::instance();
        QCOMPARE(service->thread(), QCoreApplication::instance()->thread());
        QThreadPool pool;
        pool.setMaxThreadCount(1);
        std::atomic<bool> same{false};
        pool.start([service, &same] { same.store(&EquityResearchService::instance() == service); });
        QTRY_VERIFY_WITH_TIMEOUT(same.load(), 2000);
        verify_dispatch(service, pool);
        QVERIFY(pool.waitForDone(1000));
    }

    void stopped_event_loop_does_not_wait_forever() {
        // Simulate the shutdown boundary: the GUI exists but stops processing
        // events while a worker asks for the service. No provider is contacted.
        QThreadPool pool;
        pool.setMaxThreadCount(1);
        QSemaphore finished;
        std::atomic<bool> timed_out{false};
        QElapsedTimer elapsed;
        elapsed.start();
        pool.start([&] {
            try {
                (void)EquityResearchService::instance();
            } catch (const std::runtime_error& error) {
                timed_out.store(QString::fromUtf8(error.what()).contains("initialization timed out"));
            }
            finished.release();
        });
        // Intentionally no QTRY here: pumping events would defeat this scenario.
        const bool returned = finished.tryAcquire(1, 7000);
        // If this assertion fails, allow queued initialization to drain before
        // the local pool is destroyed, so a broken fixture cannot hang the suite.
        QCoreApplication::processEvents();
        QVERIFY(returned);
        QVERIFY(timed_out.load());
        QVERIFY(elapsed.elapsed() < 7000);
        QVERIFY(pool.waitForDone(1000));
    }

  private:
    static void verify_dispatch(EquityResearchService* service, QThreadPool& pool) {
        auto promise = std::make_shared<QPromise<fincept::mcp::ToolResult>>();
        promise->start();
        const auto future = promise->future();
        auto body_on_main = std::make_shared<std::atomic<bool>>(false);
        auto callback_on_main = std::make_shared<std::atomic<bool>>(false);
        pool.start([service, promise, body_on_main, callback_on_main] {
            fincept::mcp::AsyncDispatch::callback_to_promise(
                service, {}, promise, [service, body_on_main, callback_on_main](auto resolve) {
                    body_on_main->store(QThread::currentThread() == QCoreApplication::instance()->thread());
                    auto* holder = new QObject(service);
                    QObject::connect(
                        service, &EquityResearchService::info_loaded, holder,
                        [holder, resolve, callback_on_main](fincept::services::equity::StockInfo info) {
                            callback_on_main->store(QThread::currentThread() == QCoreApplication::instance()->thread());
                            resolve(fincept::mcp::ToolResult::ok_data(QJsonObject{{"symbol", info.symbol}}));
                            holder->deleteLater();
                        });
                    QTimer::singleShot(0, service, [service] {
                        fincept::services::equity::StockInfo info;
                        info.symbol = "SYNTHETIC";
                        emit service->info_loaded(info);
                    });
                });
        });
        QTRY_VERIFY_WITH_TIMEOUT(future.isFinished(), 2000);
        QVERIFY(body_on_main->load());
        QVERIFY(callback_on_main->load());
        QVERIFY(future.result().success);
    }
};

QTEST_GUILESS_MAIN(EquityServiceThreadTest)
#include "tst_equity_service_thread.moc"
