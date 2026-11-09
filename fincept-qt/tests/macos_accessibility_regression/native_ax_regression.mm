// Real Cocoa accessibility lifetime regression fixture. No mocks, network,
// account data, subprocess agents, cross-process AX control, or settings changes.
#include <QApplication>
#include <QAccessible>
#include <QAbstractItemView>
#include <QElapsedTimer>
#include <QEventLoop>
#include <QItemSelectionModel>
#include <QListView>
#include <QStandardItemModel>
#include <QTableView>
#include <QThread>
#include <QDebug>
#include <QFileInfo>
#include <QJsonDocument>
#include <QJsonObject>
#include <QUuid>
#include <mach-o/dyld.h>
#include <mach-o/loader.h>
#include <QtGui/private/qguiapplication_p.h>
#include <QtGui/qpa/qplatformintegration.h>
#include <QtGui/qpa/qplatformaccessibility.h>
#include <cstdlib>
#include <dlfcn.h>
#import <AppKit/AppKit.h>
#import <objc/runtime.h>

// Declarations only: every implementation is supplied by the loaded qcocoa
// plugin. The fixture does not instantiate substitute accessibility classes.
@interface NSObject (FinceptNativeAXProbe)
+ (id)elementWithId:(unsigned int)identifier;
- (NSArray*)accessibilityRows;
- (NSArray*)accessibilityChildren;
- (NSArray*)accessibilitySelectedChildren;
- (NSString*)accessibilityTitle;
- (id)accessibilityValue;
@end

static void check(bool condition, const char* message) {
    if (!condition) {
        qCritical().noquote() << "ASSERTION_FAILED:" << message;
        std::exit(2);
    }
}
static void log_loaded_runtime() {
    QJsonObject images;
    for (uint32_t i = 0; i < _dyld_image_count(); ++i) {
        const QString path = QString::fromUtf8(_dyld_get_image_name(i));
        const QString name = QFileInfo(path).fileName();
        if (name != QStringLiteral("QtCore") && name != QStringLiteral("QtGui") &&
            name != QStringLiteral("QtWidgets") && name != QStringLiteral("libqcocoa.dylib"))
            continue;
        const QString component = name == QStringLiteral("libqcocoa.dylib") ? QStringLiteral("qcocoa") : name;
        check(!images.contains(component), "multiple copies of a Qt runtime component are loaded");
        const mach_header* header = _dyld_get_image_header(i);
        check(header && header->magic == MH_MAGIC_64, "expected a native64-bit runtime image");
        const auto* command = reinterpret_cast<const load_command*>(
            reinterpret_cast<const char*>(header) + sizeof(mach_header_64));
        QString uuid;
        for (uint32_t n = 0; n < header->ncmds; ++n) {
            if (command->cmd == LC_UUID) {
                const auto* uuid_command_value = reinterpret_cast<const uuid_command*>(command);
                uuid = QUuid::fromRfc4122(QByteArray(reinterpret_cast<const char*>(uuid_command_value->uuid), 16))
                           .toString(QUuid::WithoutBraces);
                break;
            }
            command = reinterpret_cast<const load_command*>(reinterpret_cast<const char*>(command) + command->cmdsize);
        }
        check(!uuid.isEmpty(), "loaded runtime image has no UUID");
        images.insert(component, QJsonObject{{"path", path}, {"uuid", uuid}});
    }
    check(images.size() == 4, "expected QtCore,QtGui,QtWidgets and real qcocoa images");
    qInfo().noquote() << "LOADED_RUNTIME_JSON" << QJsonDocument(images).toJson(QJsonDocument::Compact);
}
static void pump() {
    for (int i = 0; i < 3; ++i) {
        QCoreApplication::sendPostedEvents();
        QCoreApplication::processEvents(QEventLoop::AllEvents, 10);
    }
}
static QString native_text(id object) {
    NSString* title = [object accessibilityTitle];
    if (title.length)
        return QString::fromUtf8(title.UTF8String);
    id value = [object accessibilityValue];
    return value ? QString::fromUtf8([[value description] UTF8String]) : QString();
}
static id native_table(QAbstractItemView* view) {
    QAccessibleInterface* iface = QAccessible::queryAccessibleInterface(view);
    check(iface && iface->tableInterface(), "real Qt item view has no accessible table interface");
    Class klass = NSClassFromString(@"QMacAccessibilityElement");
    check(klass != Nil && [klass respondsToSelector:@selector(elementWithId:)],
          "real Cocoa accessibility class was not loaded");
    id element = [klass elementWithId:QAccessible::uniqueId(iface)];
    check(element != nil && [element isKindOfClass:klass], "native cached accessibility element is missing");
    return element;
}
static QString expected_text(int row, int column, int generation = -1) {
    if (generation >= 0)
        return row == 0 && column == 0 ? QStringLiteral("Socrates-g%1").arg(generation)
            : QStringLiteral("g%1-row-%2-col-%3").arg(generation).arg(row).arg(column);
    return row == 0 && column == 0 ? QStringLiteral("Socrates")
        : QStringLiteral("row-%1-col-%2").arg(row).arg(column);
}
static void populate(QStandardItemModel& model, int rows, int columns, int generation = -1) {
    model.clear();
    model.setColumnCount(columns);
    model.setRowCount(rows);
    for (int row = 0; row < rows; ++row)
        for (int column = 0; column < columns; ++column)
            model.setData(model.index(row, column), expected_text(row, column, generation));
}
static void select_first(QAbstractItemView* view) {
    check(view->model()->rowCount() > 0, "selection requires synthetic rows");
    view->setCurrentIndex(view->model()->index(0, 0));
    view->selectionModel()->select(view->model()->index(0, 0), QItemSelectionModel::ClearAndSelect | QItemSelectionModel::Rows);
    pump();
}
static void query_cells(id table, int rows, int columns, int generation = -1) {
    NSArray* native_rows = [table accessibilityRows];
    check(static_cast<int>(native_rows.count) == rows, "native row count differs from live model");
    for (int row = 0; row < rows; ++row) {
        NSArray* cells = [native_rows[row] accessibilityChildren];
        check(static_cast<int>(cells.count) == columns, "native cell count differs from live model");
        for (int column = 0; column < columns; ++column) {
            // A title/value lookup promotes Cocoa's placeholder into the real
            // QAccessibleCache, exercising the ownership path behind the crash.
            const QString text = native_text(cells[column]);
            check(text == expected_text(row, column, generation),
                  "native cell has stale or incorrect generation-specific text");
        }
    }
}
static void assert_selected_socrates(id table, int generation = -1) {
    NSArray* selected = [table accessibilitySelectedChildren];
    check(selected.count > 0, "native selected children disappeared after model change");
    bool found = false;
    for (id cell in selected)
        found = found || native_text(cell) == expected_text(0, 0, generation);
    check(found, "native selected children no longer contain Socrates");
}
static void show(QAbstractItemView& view) {
    view.setWindowTitle(QStringLiteral("Fincept synthetic accessibility regression"));
    view.resize(480, 260);
    view.show();
    pump();
    check(view.isVisible() && view.windowHandle(), "synthetic Cocoa window was not created");
}
static void list_reset(int iterations) {
    QListView view;
    QStandardItemModel model;
    populate(model, 3, 1, 0);
    view.setModel(&model);
    show(view);
    for (int i = 0; i < iterations; ++i) {
        qInfo() << "ITERATION" << i << "list_reset";
        @autoreleasepool {
            select_first(&view);
            id table = native_table(&view);
            query_cells(table, 3 + i % 3, 1, i);
            assert_selected_socrates(table, i);
            model.clear(); // real begin/endResetModel -> item-view AX cache reset
            pump();
        } // drain real Cocoa arrays after the cache invalidated their cells
        pump();
        const int next_generation = i + 1;
        const int next_count = 3 + next_generation % 3;
        populate(model, next_count, 1, next_generation);
        pump();
        @autoreleasepool { query_cells(native_table(&view), next_count, 1, next_generation); }
    }
}
static void table_remove_selected(int iterations) {
    QTableView view;
    QStandardItemModel model;
    populate(model, 3, 2);
    view.setModel(&model);
    view.setSelectionBehavior(QAbstractItemView::SelectRows);
    show(view);
    for (int i = 0; i < iterations; ++i) {
        qInfo() << "ITERATION" << i << "table_remove_selected";
        select_first(&view);
        id table = native_table(&view);
        @autoreleasepool {
            query_cells(table, 3, 2);
            assert_selected_socrates(table);
        } // discard temporary arrays before changing the model
        @autoreleasepool {
            model.setRowCount(2); // selected row0 remains: its interface must survive
            pump();
        } // release removed native rows BEFORE querying the cached selection
        @autoreleasepool {
            // Do this first: traversing new cells could recreate an incorrectly
            // deleted selected interface and conceal QTBUG-149612.
            assert_selected_socrates(table);
            query_cells(table, 2, 2);
        }
        pump();
        populate(model, 3, 2);
        pump();
    }
}
static void table_teardown(int iterations) {
    for (int i = 0; i < iterations; ++i) {
        qInfo() << "ITERATION" << i << "table_teardown";
        @autoreleasepool {
            auto* view = new QTableView;
            auto* model = new QStandardItemModel(view);
            populate(*model, 3, 2);
            view->setModel(model);
            show(*view);
            select_first(view);
            id table = native_table(view);
            query_cells(table, 3, 2);
            // A native client may retain row objects beyond widget destruction.
            // Balance only our retain; never release a borrowed cache object.
            NSArray* held_rows = [[table accessibilityRows] retain];
            delete view;
            pump();
            [held_rows release];
        }
        pump();
    }
}
int main(int argc, char** argv) {
    QApplication app(argc, argv);
    app.setQuitOnLastWindowClosed(false);
    const QStringList args = app.arguments();
    const int scenario_index = args.indexOf(QStringLiteral("--scenario"));
    const QString scenario = scenario_index >= 0 ? args.value(scenario_index + 1) : QString();
    const int iteration_index = args.indexOf(QStringLiteral("--iterations"));
    bool valid_iterations = false;
    const int iterations = iteration_index >= 0 ? args.value(iteration_index + 1).toInt(&valid_iterations) : 30;
    check(iteration_index < 0 || (valid_iterations && iterations > 0 && iterations <= 1000), "invalid iteration count");
    check(QGuiApplication::platformName() == QStringLiteral("cocoa"), "fixture requires Cocoa; offscreen/minimal is not evidence");
    check(QString::fromLatin1(qVersion()) == QStringLiteral("6.8.3"), "fixture must run against pinned Qt6.8.3");
    log_loaded_runtime();
    // Process-local activation exercises actual delivery. This is not a system
    // accessibility preference and never disables assistive technology.
    auto* platform = QGuiApplicationPrivate::platformIntegration();
    check(platform && platform->accessibility(), "real Cocoa accessibility backend is missing");
    platform->accessibility()->setActive(true);
    check(QAccessible::isActive(), "Qt accessibility did not activate in this test process");
    Class klass = NSClassFromString(@"QMacAccessibilityElement");
    check(klass != Nil, "Cocoa accessibility runtime class missing");
    Method factory = class_getClassMethod(klass, @selector(elementWithId:));
    Dl_info image{};
    if (factory && dladdr(reinterpret_cast<void*>(method_getImplementation(factory)), &image))
        qInfo().noquote() << "COCOA_PLUGIN" << image.dli_fname;
    qInfo().noquote() << "RUNTIME" << qVersion() << "SCENARIO" << scenario << "ITERATIONS" << iterations;
    if (scenario == QStringLiteral("list_reset")) list_reset(iterations);
    else if (scenario == QStringLiteral("table_remove_selected")) table_remove_selected(iterations);
    else if (scenario == QStringLiteral("table_teardown")) table_teardown(iterations);
    else check(false, "unknown scenario");
    qInfo().noquote() << "SCENARIO_PASS" << scenario;
    return 0;
}
