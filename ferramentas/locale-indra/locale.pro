QT += core widgets gui network
CONFIG += plugin c++17
TEMPLATE = lib
TARGET = calamares_viewmodule_indra_locale
INCLUDEPATH += /usr/include/libcalamares
LIBS += -lcalamares -lcalamaresui -lyaml-cpp
HEADERS += $$files(*.h) $$files(timezonewidget/*.h)
SOURCES += Config.cpp LCLocaleDialog.cpp LocaleConfiguration.cpp LocaleNames.cpp LocalePage.cpp LocaleViewStep.cpp SetTimezoneJob.cpp timezonewidget/timezonewidget.cpp timezonewidget/TimeZoneImage.cpp
RESOURCES += locale.qrc
QMAKE_CXXFLAGS += -fvisibility=hidden -fvisibility-inlines-hidden
DEFINES += PLUGINDLLEXPORT_PRO
