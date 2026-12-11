#ifndef CHANNELCONTROLS_HPP
#define CHANNELCONTROLS_HPP

#include <gui_generated/containers/channelControlsBase.hpp>
#include <images/BitmapDatabase.hpp>
#include <touchgfx/Color.hpp>

class channelControls : public channelControlsBase
{
public:
    channelControls();
    virtual ~channelControls() {}

    virtual void initialize();

    virtual void setColors(uint8_t channel);
    virtual void setSetpoint(float setpoint);
    virtual void togglePower() override;
protected:
};

#endif // CHANNELCONTROLS_HPP
