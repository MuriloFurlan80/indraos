QT += core gui widgets
TEMPLATE = lib
CONFIG += plugin c++17
TARGET = indra_rede
INCLUDEPATH += /usr/include/libcalamares
LIBS += -lcalamares -lcalamaresui
QMAKE_CXXFLAGS += -fvisibility=hidden -fvisibility-inlines-hidden
DEFINES += PLUGINDLLEXPORT_PRO
SOURCES += rede.cpp
