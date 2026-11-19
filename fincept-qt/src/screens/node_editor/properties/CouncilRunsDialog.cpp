#include "screens/node_editor/properties/CouncilRunsDialog.h"

#include "services/workflow/CouncilResearchService.h"

#include <QComboBox>
#include <QDesktopServices>
#include <QDialog>
#include <QFile>
#include <QFileInfo>
#include <QHBoxLayout>
#include <QLabel>
#include <QMessageBox>
#include <QPointer>
#include <QPushButton>
#include <QSignalBlocker>
#include <QTextBrowser>
#include <QTimer>
#include <QUrl>
#include <QVBoxLayout>

namespace fincept::workflow {
namespace council_dialog_detail {
class ReportBrowser final : public QTextBrowser {
  public:
    explicit ReportBrowser(QWidget* parent) : QTextBrowser(parent) {
        setReadOnly(true);
        setOpenLinks(false);
        setOpenExternalLinks(false);
        connect(this, &QTextBrowser::anchorClicked, this, [](const QUrl& url) {
            if (research::is_public_citation(url))
                QDesktopServices::openUrl(url);
        });
    }
    QVariant loadResource(int, const QUrl&) override { return {}; }
};
QString readable_state(const QString& state) {
    if (state == "prepared")
        return "Prepared — not launched";
    if (state == "launch_pending")
        return "Launch pending";
    if (state == "handoff_accepted")
        return "Handoff accepted — research not yet complete";
    if (state == "externally_running")
        return "Research running in Orca";
    if (state == "start_unknown")
        return "Launch status unknown — do not start again";
    if (state == "observation_unknown")
        return "Needs status reconciliation";
    if (state == "validating")
        return "Validating council artifacts";
    if (state == "completed")
        return "Completed — report and method validated";
    if (state == "partial")
        return "Partial — full council did not complete";
    if (state == "failed")
        return "Failed — outputs preserved";
    return "Status unavailable";
}
class RunsDialog final : public QDialog {
  public:
    RunsDialog(QWidget* parent, const QString& selected)
        : QDialog(parent), service_(CouncilResearchService::instance()) {
        setObjectName("councilRunsDialog");
        setWindowTitle(tr("Full Council runs"));
        resize(900, 610);
        auto* layout = new QVBoxLayout(this);
        auto* intro =
            new QLabel(tr("Full Council runs in Orca using your existing council setup. It continues separately "
                          "from Fincept and uses existing external agent permissions. Closing this view, stopping "
                          "Nodes or quitting "
                          "Fincept does not stop those agents. A handoff is not a finished research report."),
                       this);
        intro->setTextFormat(Qt::PlainText);
        intro->setWordWrap(true);
        layout->addWidget(intro);
        selection_ = new QComboBox(this);
        selection_->setObjectName("councilRunSelector");
        selection_->setAccessibleName(tr("Council research run"));
        layout->addWidget(selection_);
        detail_ = new QLabel(this);
        detail_->setObjectName("councilRunDetails");
        detail_->setTextFormat(Qt::PlainText);
        detail_->setWordWrap(true);
        detail_->setTextInteractionFlags(Qt::TextSelectableByMouse);
        layout->addWidget(detail_, 1);
        auto* buttons = new QHBoxLayout;
        refresh_ = new QPushButton(tr("REFRESH STATUS"), this);
        open_ = new QPushButton(tr("OPEN IN ORCA"), this);
        report_ = new QPushButton(tr("VIEW COUNCIL REPORT"), this);
        artifacts_ = new QPushButton(tr("MEMBER REPORTS & SCORECARD"), this);
        for (auto* button : {refresh_, open_, report_, artifacts_})
            buttons->addWidget(button);
        layout->addLayout(buttons);
        auto* close = new QPushButton(tr("CLOSE"), this);
        layout->addWidget(close, 0, Qt::AlignRight);
        connect(close, &QPushButton::clicked, this, &QDialog::accept);
        connect(refresh_, &QPushButton::clicked, this, [this] { service_.refresh(directory()); });
        connect(open_, &QPushButton::clicked, this, [this] { service_.open_in_orca(directory()); });
        connect(report_, &QPushButton::clicked, this, [this] { open_report(); });
        connect(artifacts_, &QPushButton::clicked, this, [this] { open_artifacts(); });
        connect(selection_, &QComboBox::currentIndexChanged, this, [this] {
            render();
            service_.refresh(directory());
        });
        connect(&service_, &CouncilResearchService::handoff_changed, this,
                [this](const QString&) { reload(directory()); });
        auto* timer = new QTimer(this);
        timer->setInterval(15000);
        connect(timer, &QTimer::timeout, this, [this] {
            const QString state = service_.handoff(directory()).value("response").toObject().value("state").toString();
            if (state != "completed" && state != "failed" && state != "partial")
                service_.refresh(directory());
        });
        timer->start();
        reload(selected);
        if (!directory().isEmpty())
            service_.refresh(directory());
    }

  private:
    QString directory() const { return selection_->currentData().toString(); }
    void reload(const QString& selected) {
        const QSignalBlocker block(selection_);
        selection_->clear();
        for (const auto& value : service_.handoffs()) {
            const auto record = value.toObject();
            const auto request = record.value("request").toObject();
            const auto response = record.value("response").toObject();
            selection_->addItem(request.value("ticker").toString() + " · " + record.value("created_at").toString() +
                                    " · " + readable_state(response.value("state").toString()),
                                request.value("analysis_dir").toString());
        }
        const int index = selection_->findData(selected);
        if (index >= 0)
            selection_->setCurrentIndex(index);
        render();
    }
    void render() {
        const auto record = service_.handoff(directory());
        const auto request = record.value("request").toObject();
        const auto response = record.value("response").toObject();
        const bool busy = service_.is_busy(directory());
        const bool exists = !record.isEmpty();
        refresh_->setEnabled(exists && !busy);
        open_->setEnabled(exists && !busy && response.value("can_open").toBool(false));
        const bool completed = response.value("completed").toBool();
        report_->setEnabled(completed && !busy);
        artifacts_->setEnabled(completed && !busy);
        if (!exists) {
            detail_->setText(
                tr("No external Council handoffs yet. Choose Full Council when executing Company Research."));
            return;
        }
        QString text = readable_state(response.value("state").toString()) + (busy ? " — checking…" : "") + "\n\n" +
                       response.value("message").toString() + "\n\nCompany: " + request.value("ticker").toString() +
                       "\nRequest: " + request.value("request_id").toString() + "\nShared paid research: " +
                       (request.value("synthesis_policy") == "reuse_only"
                            ? QString("reuse completed evidence only; no new synthesis")
                            : QString("at most one deep synthesis task, owned by the chair")) +
                       "\nAnalysis folder: " + directory();
        for (const auto* key : {"run_id", "task_id", "dispatch_id"})
            if (!response.value(key).toString().isEmpty())
                text += "\n" + QString::fromLatin1(key) + ": " + response.value(key).toString();
        if (response.value("cleanup_pending").toBool())
            text += "\nOwned workspace cleanup is still pending.";
        if (!record.value("action_message").toString().isEmpty())
            text += "\n\n" + record.value("action_message").toString();
        detail_->setText(text);
    }
    void open_report() {
        const QString selected = directory();
        QPointer<RunsDialog> self(this);
        // Ask the helper to re-hash all imported artifacts at the time of opening.
        service_.refresh(selected, [self, selected](const QJsonObject& response) {
            if (!self)
                return;
            const auto request = self->service_.handoff(selected).value("request").toObject();
            const QString path = response.value("report_path").toString();
            if (!response.value("completed").toBool() ||
                !research::is_safe_report_path(request.value("research_root").toString(), selected, path)) {
                QMessageBox::warning(
                    self, tr("Council report"),
                    response.value("message").toString(tr("A complete validated Council report is not available.")));
                return;
            }
            QFile file(path);
            if (!file.open(QIODevice::ReadOnly))
                return;
            const auto bytes = file.read(2 * 1024 * 1024 + 1);
            if (bytes.isEmpty() || bytes.size() > qsizetype{2} * 1024 * 1024 || file.error() != QFileDevice::NoError)
                return;
            QDialog dialog(self);
            dialog.setWindowTitle(tr("Full Council research report"));
            dialog.resize(1050, 780);
            auto* layout = new QVBoxLayout(&dialog);
            auto* browser = new ReportBrowser(&dialog);
            browser->setMarkdown(QString::fromUtf8(bytes));
            layout->addWidget(browser);
            auto* close = new QPushButton(tr("CLOSE"), &dialog);
            connect(close, &QPushButton::clicked, &dialog, &QDialog::accept);
            layout->addWidget(close, 0, Qt::AlignRight);
            dialog.exec();
        });
    }
    void open_artifacts() {
        const QString selected = directory();
        QPointer<RunsDialog> self(this);
        service_.refresh(selected, [self, selected](const QJsonObject& response) {
            if (!self || !response.value("completed").toBool())
                return;
            const QString path = selected + "/council-artifacts";
            const QFileInfo info(path);
            if (info.isDir() && !info.isSymLink() && info.canonicalFilePath() == path)
                QDesktopServices::openUrl(QUrl::fromLocalFile(path));
        });
    }
    CouncilResearchService& service_;
    QComboBox* selection_ = nullptr;
    QLabel* detail_ = nullptr;
    QPushButton *refresh_ = nullptr, *open_ = nullptr, *report_ = nullptr, *artifacts_ = nullptr;
};
} // namespace council_dialog_detail
void show_council_runs(QWidget* parent, const QString& directory) {
    council_dialog_detail::RunsDialog dialog(parent, directory);
    dialog.exec();
}
} // namespace fincept::workflow
