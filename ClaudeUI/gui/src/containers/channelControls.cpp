#include <gui/containers/channelControls.hpp>
#include <cmath>

channelControls::channelControls()
{

}

void channelControls::initialize()
{
    channelControlsBase::initialize();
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

    float theta = (-135.0f + 270.0f * (setpoint - 20.0f) / 80.0f) * PI / 180.0f;

    int16_t x = cx + (int16_t)lroundf(R * sinf(theta)) - offset;
    int16_t y = cy - (int16_t)lroundf(R * cosf(theta)) - offset;

    knob.setXY(x, y);

    setPointCircle.setValue(setpoint);

    Unicode::snprintfFloat(setPointTextBuffer, SETPOINTTEXT_SIZE, "%.1f", setpoint);
    setPointText.invalidate();

}

void channelControls::togglePower()
{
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