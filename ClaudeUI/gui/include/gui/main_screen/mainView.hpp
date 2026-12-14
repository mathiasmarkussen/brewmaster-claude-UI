#ifndef MAINVIEW_HPP
#define MAINVIEW_HPP

#include <gui_generated/main_screen/mainViewBase.hpp>
#include <gui/main_screen/mainPresenter.hpp>

class mainView : public mainViewBase
{
public:
    mainView();
    virtual ~mainView() {}
    virtual void setupScreen();
    virtual void tearDownScreen();

    /**
     * Access to the channel 1 (amber) controls container.
     */
    channelControls& getChannel1Controls() { return channel1Controls; }

    /**
     * Access to the channel 2 (green) controls container.
     */
    channelControls& getChannel2Controls() { return channel2Controls; }
protected:
};

#endif // MAINVIEW_HPP
