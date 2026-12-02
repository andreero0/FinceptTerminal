// EquityResearchService lifecycle is isolated so cold MCP initialization can be tested without provider or database access.
#include "services/equity/EquityResearchService.h"

#include <QCoreApplication>
#include <QSemaphore>
#include <QThread>

#include <exception>
#include <memory>
#include <stdexcept>

namespace fincept::services::equity {

// ── Singleton ─────────────────────────────────────────────────────────────────
EquityResearchService& EquityResearchService::instance() {
    auto* app = QCoreApplication::instance();
    if (!app || QCoreApplication::closingDown())
        throw std::runtime_error("Equity research requires a running application");

    // MCP's first caller may be a pool thread with no event loop. Construct on
    // the application thread BEFORE entering the static initialization guard;
    // otherwise a cold worker can hold that guard while the GUI waits for it.
    // The constructor creates its QTimer and connections on their final owner.
    if (QThread::currentThread() != app->thread()) {
        struct Initialization {
            QSemaphore ready;
            EquityResearchService* service = nullptr;
            std::exception_ptr error;
        };
        auto pending = std::make_shared<Initialization>();
        const bool queued = QMetaObject::invokeMethod(
            app,
            [pending] {
                try {
                    pending->service = &EquityResearchService::instance();
                } catch (...) {
                    pending->error = std::current_exception();
                }
                pending->ready.release();
            },
            Qt::QueuedConnection);
        // Do not block shutdown indefinitely if the application's event loop
        // has stopped. A late queued callback owns its state independently.
        if (!queued || !pending->ready.tryAcquire(1, 5000))
            throw std::runtime_error("Equity research initialization timed out waiting for the application thread");
        if (pending->error)
            std::rethrow_exception(pending->error);
        return *pending->service;
    }

    static EquityResearchService inst;
    return inst;
}

EquityResearchService::EquityResearchService(QObject* parent) : QObject(parent) {}

} // namespace fincept::services::equity
