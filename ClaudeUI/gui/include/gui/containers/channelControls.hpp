#ifndef CHANNELCONTROLS_HPP
#define CHANNELCONTROLS_HPP

#include <gui_generated/containers/channelControlsBase.hpp>
#include <images/BitmapDatabase.hpp>
#include <touchgfx/Callback.hpp>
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
    virtual void tempStepDown() override;
    virtual void tempStepUp() override;

    /**
     * Updates the current-temperature display (arc + text) from the model.
     *
     * @param temp Current temperature in deg C.
     */
    virtual void setCurrentTemp(float temp);

    /**
     * Sets probe-connection state from the model. When the probe is
     * disconnected the temperature display shows "—.-" and the channel
     * cannot be switched on.
     *
     * @param connected True while a probe is connected.
     */
    virtual void setProbeConnected(bool connected);

    /**
     * Registers a callback invoked whenever the setpoint changes (knob drag or
     * programmatic setSetpoint). The callback receives the new setpoint and
     * this container's channel id.
     *
     * @param cb Callback, or 0 to unregister.
     */
    void setSetpointCallback(touchgfx::GenericCallback<float, uint8_t>* cb);

protected:
    void applyPowerAppearance(bool off);

    /**
     * Drag callback registered on the knob. Converts the global touch
     * position to an angle on the dial ring and updates the setpoint.
     */
    void knobDragged(int16_t globalX, int16_t globalY);

    void stepSetpoint(float delta);

    uint8_t channel_ = 1;          // 1 = amber, 2 = green (see setColors)
    int savedOutputValue = 42;     // output % before switching off (Designer initial value)
    touchgfx::GenericCallback<float, uint8_t>* setpointCallback_ = 0;
    float setpoint_ = 20.0f;       // last value passed to setSetpoint
    bool probeConnected_ = true;   // probe state, pushed from the model on activate and each tick
    float lastTemp_ = 20.0f;       // last model temperature, kept so the display can re-render on probe change
};

#endif // CHANNELCONTROLS_HPP
