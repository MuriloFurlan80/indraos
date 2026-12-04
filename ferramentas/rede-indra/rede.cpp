#include "utils/PluginFactory.h"
#include "viewpages/ViewStep.h"
#include <QLabel>
#include <QPointer>
#include <QProcess>
#include <QPushButton>
#include <QTimer>
#include <QVBoxLayout>
#include <QWidget>

class Rede : public Calamares::ViewStep
{
    Q_OBJECT
public:
    explicit Rede(QObject* parent = nullptr) : ViewStep(parent), page(new QWidget)
    {
        auto* layout = new QVBoxLayout(page);
        auto* title = new QLabel(tr("Conexão de rede"), page);
        auto font = title->font();
        font.setBold(true);
        title->setFont(font);
        layout->addWidget(title);
        status = new QLabel(page);
        status->setTextFormat(Qt::PlainText);
        status->setWordWrap(true);
        layout->addWidget(status);
        auto* hint = new QLabel(tr("Para baixar ambientes adicionais, conecte o cabo ou escolha uma rede Wi-Fi. Para instalar somente o Cinnamon, você pode avançar sem internet."), page);
        hint->setWordWrap(true);
        layout->addWidget(hint);
        auto* open = new QPushButton(tr("Escolher rede Wi-Fi…"), page);
        layout->addWidget(open, 0, Qt::AlignLeft);
        auto* message = new QLabel(page);
        message->setWordWrap(true);
        layout->addWidget(message);
        layout->addStretch();
        connect(open, &QPushButton::clicked, this, [this, open, message] {
            if (panel.state() != QProcess::NotRunning) return;
            message->setText(tr("Selecione a rede no painel e volte ao instalador para continuar."));
            open->setEnabled(false);
            panel.start("/usr/bin/cinnamon-settings", {"network"});
        });
        connect(&panel, &QProcess::finished, this, [this, open, message](int code, QProcess::ExitStatus) {
            open->setEnabled(true);
            message->setText(code ? tr("O painel de rede foi encerrado. Você pode abri-lo novamente.") : QString());
            refresh();
        });
        connect(&panel, &QProcess::errorOccurred, this, [open, message](QProcess::ProcessError) {
            open->setEnabled(true);
            message->setText(tr("Não foi possível abrir o painel de rede."));
        });
        auto env = QProcessEnvironment::systemEnvironment();
        env.insert("LC_ALL", "C");
        query.setProcessEnvironment(env);
        connect(&query, &QProcess::finished, this, [this](int code, QProcess::ExitStatus) {
            const auto devices = QString::fromUtf8(query.readAllStandardOutput()).split('\n');
            QStringList links;
            for (const auto& line : devices) {
                if (line.startsWith("ethernet:connected:")) links << tr("Cabo conectado");
                if (line.startsWith("wifi:connected:")) links << tr("Wi-Fi conectado") + " — " + line.section(':',2);
            }
            status->setText(code ? tr("NetworkManager indisponível.") :
                (links.isEmpty() ? tr("Sem conexão por cabo ou Wi-Fi.") : links.join(" · ")));
        });
        timer.setInterval(4000);
        connect(&timer, &QTimer::timeout, this, &Rede::refresh);
    }
    ~Rede() override { if (page && !page->parent()) delete page; }
    QString prettyName() const override { return tr("Rede"); }
    QWidget* widget() override { return page; }
    bool isNextEnabled() const override { return true; }
    bool isBackEnabled() const override { return true; }
    bool isAtBeginning() const override { return true; }
    bool isAtEnd() const override { return true; }
    Calamares::JobList jobs() const override { return {}; }
    void onActivate() override { refresh(); timer.start(); }
    void onLeave() override { timer.stop(); if (panel.state()!=QProcess::NotRunning) panel.terminate(); }
private:
    void refresh() {
        if (query.state() == QProcess::NotRunning)
            query.start("/usr/bin/nmcli", {"--colors","no","--escape","no","-t","-f","TYPE,STATE,CONNECTION","device","status"});
    }
    QPointer<QWidget> page;
    QLabel* status;
    QTimer timer;
    QProcess panel, query;
};
CALAMARES_PLUGIN_FACTORY_DECLARATION(RedeFactory)
CALAMARES_PLUGIN_FACTORY_DEFINITION(RedeFactory, registerPlugin<Rede>();)
#include "rede.moc"
