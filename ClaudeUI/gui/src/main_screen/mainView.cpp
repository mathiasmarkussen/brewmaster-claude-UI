#include <gui/main_screen/mainView.hpp>

mainView::mainView()
{

}

void mainView::setupScreen()
{
    mainViewBase::setupScreen();

    channel2Controls.setColors(2);

    channel1Controls.setSetpoint(60);
    channel2Controls.setSetpoint(80);
}

void mainView::tearDownScreen()
{
    mainViewBase::tearDownScreen();
}
