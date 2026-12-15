#include <gui/main_screen/mainView.hpp>
#include <gui/main_screen/mainPresenter.hpp>
#include <gui/model/Model.hpp>

mainPresenter::mainPresenter(mainView& v)
    : view(v)
{

}

Channel& mainPresenter::channel(uint8_t id)
{
    return model->channel(id);
}

void mainPresenter::onModelTick()
{
    view.getChannel1Controls().setProbeConnected(channel(1).probeConnected);
    view.getChannel2Controls().setProbeConnected(channel(2).probeConnected);

    view.getChannel1Controls().setCurrentTemp(channel(1).currentTemp);
    view.getChannel2Controls().setCurrentTemp(channel(2).currentTemp);
}

void mainPresenter::onSetpointChanged(float setpoint, uint8_t id)
{
    channel(id).setpoint = setpoint;
}

void mainPresenter::activate()
{
    setpointCallback = Callback<mainPresenter, float, uint8_t>(this, &mainPresenter::onSetpointChanged);
    view.getChannel1Controls().setSetpointCallback(&setpointCallback);
    view.getChannel2Controls().setSetpointCallback(&setpointCallback);

    view.getChannel1Controls().setProbeConnected(channel(1).probeConnected);
    view.getChannel2Controls().setProbeConnected(channel(2).probeConnected);
}

void mainPresenter::deactivate()
{
    // The model keeps ticking while this screen is inactive, so detach the
    // containers' callbacks to avoid writing through a dead presenter.
    view.getChannel1Controls().setSetpointCallback(0);
    view.getChannel2Controls().setSetpointCallback(0);
}
