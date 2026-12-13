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
    void applyPowerAppearance(bool off);

    /**
     * Drag callback registered on the knob. Converts the global touch
     * position to an angle on the dial ring and updates the setpoint.
     */
    void knobDragged(int16_t globalX, int16_t globalY);

    uint8_t channel_ = 1;          // 1 = amber, 2 = green (see setColors)
    int savedOutputValue = 42;     // output % before switching off (Designer initial value)
};

#endif // CHANNELCONTROLS_HPP
