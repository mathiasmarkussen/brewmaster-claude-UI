#include <cstdlib>
#include <gui/containers/channelControls.hpp>
#include <cmath>

channelControls::channelControls()
{

}

void channelControls::initialize()
{
    channelControlsBase::initialize();

    // Start on; setProbeConnected(false) from the presenter switches a probe-less channel off.
    powerToggle.forceState(false);
    applyPowerAppearance(false);

    // The knob reports the global touch position on press and while
    // sliding; knobDragged() converts it to a setpoint.
    knob.setDragCallback(touchgfx::Callback<channelControls, int16_t, int16_t>(this, &channelControls::knobDragged));
}

void channelControls::setColors(uint8_t channel)
{
    channel_ = channel;

    // setBitmaps() resets the ToggleButton to its released (ON) pill, so
    // remember the shown pill first and restore it afterwards.
    const bool off = powerToggle.getState();

    if (channel == 2)
    {
        badgeOn.setBitmap(touchgfx::Bitmap(BITMAP_BADGE_CH2_ID));
        badgeOff.setBitmap(touchgfx::Bitmap(BITMAP_BADGE_CH2_OFF_ID));
        powerToggle.setBitmaps(touchgfx::Bitmap(BITMAP_PILL_ON_GREEN_ID), touchgfx::Bitmap(BITMAP_PILL_OFF_ID));
    }
    else
    {
        badgeOn.setBitmap(touchgfx::Bitmap(BITMAP_BADGE_CH1_ID));
        badgeOff.setBitmap(touchgfx::Bitmap(BITMAP_BADGE_CH1_OFF_ID));
        powerToggle.setBitmaps(touchgfx::Bitmap(BITMAP_PILL_ON_AMBER_ID), touchgfx::Bitmap(BITMAP_PILL_OFF_ID));
    }
    powerToggle.forceState(off);

    applyPowerAppearance(off);
}

void channelControls::applyPowerAppearance(bool off)
{
    colortype mainColor;
    colortype setPointColor;

    if (channel_ == 2)
    {
        mainColor = touchgfx::Color::getColorFromRGB(154, 205, 75);     // #9ACD4B green
        setPointColor = touchgfx::Color::getColorFromRGB(85, 101, 46);  // #55652E, 38% on ring track
    }
    else
    {
        mainColor = touchgfx::Color::getColorFromRGB(245, 165, 36);     // #F5A524 amber
        setPointColor = touchgfx::Color::getColorFromRGB(120, 86, 32);  // #785620, 38% on ring track
    }

    const colortype offColor = touchgfx::Color::getColorFromRGB(138, 131, 118);        // #8A8376
    const colortype offSetPointColor = touchgfx::Color::getColorFromRGB(79, 73, 63);   // #4F493F

    badgeOn.setVisible(!off);

    tempCirclePainter.setColor(off ? offColor : mainColor);
    setPointCirclePainter.setColor(off ? offSetPointColor : setPointColor);
    statusText.setColor(off ? offColor : mainColor);
    setPointText.setColor(off ? offColor : mainColor);
    lineProgressOutputPainter.setColor(off ? offColor : mainColor);

    knob.setColors(off ? static_cast<uint8_t>(0) : channel_);
}

void channelControls::setSetpoint(float setpoint)
{
    constexpr float PI = 3.14159265f;
    const int16_t cx = 200;   // channel 2: 601
    const int16_t cy = 248;
    const float   R  = 132.0f;
    const uint8_t offset = knob.getWidth() / 2;

    setpoint_ = setpoint;

    float theta = (-135.0f + 270.0f * (setpoint - 20.0f) / 80.0f) * PI / 180.0f;

    int16_t x = cx + (int16_t)lroundf(R * sinf(theta)) - offset;
    int16_t y = cy - (int16_t)lroundf(R * cosf(theta)) - offset;

    knob.invalidate();
    knob.setXY(x, y);
    knob.invalidate();

    setPointCircle.setValue(setpoint);

    Unicode::snprintfFloat(setPointTextBuffer, SETPOINTTEXT_SIZE, "%.1f", setpoint);
    setPointText.invalidate();

    if (setpointCallback_ != 0 && setpointCallback_->isValid())
    {
        setpointCallback_->execute(setpoint, channel_);
    }
}

void channelControls::setCurrentTemp(float temp)
{
    lastTemp_ = temp;

    if (!probeConnected_)
    {
        // No probe: the arc is empty and the text shows "--.-".
        tempCircle.setValue(20); // range minimum (see setRange in the Designer)
        Unicode::strncpy(tempTextBuffer, "--.-", TEMPTEXT_SIZE);
        tempText.invalidate();
        if (!powerToggle.getState())
        {
            powerToggle.forceState(true);
            applyPowerAppearance(true);
            invalidate();
        }
        return;
    }

    tempCircle.setValue(temp);

    Unicode::snprintfFloat(tempTextBuffer, TEMPTEXT_SIZE, "%.1f", temp);
    tempText.invalidate();
}

void channelControls::setProbeConnected(bool connected)
{
    if (probeConnected_ == connected)
    {
        return;
    }
    probeConnected_ = connected;
    powerToggle.setTouchable(connected);

    if (!connected)
    {
        powerToggle.forceState(true);
        applyPowerAppearance(true);
        invalidate();
    }

    // Re-render immediately with the last known temperature so the change
    // is visible without waiting for the next ~1 Hz model tick.
    setCurrentTemp(lastTemp_);
}

void channelControls::setSetpointCallback(touchgfx::GenericCallback<float, uint8_t>* cb)
{
    setpointCallback_ = cb;
}

void channelControls::knobDragged(int16_t globalX, int16_t globalY)
{
    constexpr float PI = 3.14159265f;

    // Ring center in channelControls-local coordinates (both channels);
    // add the widget's global position to get the screen-space center.
    const int16_t cx = 200;
    const int16_t cy = 248;

    // Angle from the ring center, 0 deg = straight up, positive clockwise.
    float theta = atan2f((float)(globalX - cx), (float)(cy - globalY)) * 180.0f / PI;

    // Clamp to the dial's travel range (-135 deg .. +135 deg).
    if (theta < -135.0f)
    {
        theta = -135.0f;
    }
    else if (theta > 135.0f)
    {
        theta = 135.0f;
    }

    // Map the angle onto the 20..100 setpoint range, snapped to 0.5 degree steps.
    const float setpoint = 20.0f + 80.0f * (theta + 135.0f) / 270.0f;
    setSetpoint(roundf(setpoint * 2.0f) / 2.0f);
}

void channelControls::tempStepDown()
{
    stepSetpoint(-0.1f);
}

void channelControls::tempStepUp()
{
    stepSetpoint(0.1f);
}

void channelControls::stepSetpoint(float delta)
{
    // Round to tenths so repeated float steps do not drift.
    float setpoint = roundf((setpoint_ + delta) * 10.0f) / 10.0f;

    if (setpoint < 20.0f)
    {
        setpoint = 20.0f;
    }
    else if (setpoint > 100.0f)
    {
        setpoint = 100.0f;
    }

    if (setpoint != setpoint_)
    {
        setSetpoint(setpoint);
    }
}

void channelControls::togglePower()
{
    if (!probeConnected_)
    {
        powerToggle.forceState(true);
        applyPowerAppearance(true);
        invalidate();
        return;
    }

    // ToggleButton swaps its bitmaps on release, before this callback runs,
    // so getState() == true means the OFF pill is now showing.
    const bool off = powerToggle.getState();

    if (off)
    {
        savedOutputValue = lineProgressOutput.getValue();
        lineProgressOutput.setValue(0); // heater disabled: no output
    }
    else
    {
        lineProgressOutput.setValue(savedOutputValue);
    }

    applyPowerAppearance(off);
    invalidate();
}