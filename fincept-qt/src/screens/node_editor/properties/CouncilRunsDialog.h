#pragma once
#include <QString>
class QWidget;
namespace fincept::workflow {
void show_council_runs(QWidget* parent, const QString& analysis_directory = {});
}
