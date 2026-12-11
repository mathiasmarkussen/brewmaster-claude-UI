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
    colortype mainColor;
    colortype setPointColor;

    if (channel == 2)
    {
        mainColor = touchgfx::Color::getColorFromRGB(154, 205, 75);
        setPointColor = touchgfx::Color::getColorFromRGB(75, 94, 39);

        badgeOn.setBitmap(touchgfx::Bitmap(BITMAP_BADGE_CH2_ID));
        badgeOff.setBitmap(touchgfx::Bitmap(BITMAP_BADGE_CH2_OFF_ID));
        powerToggle.setBitmaps(touchgfx::Bitmap(BITMAP_PILL_ON_GREEN_ID), touchgfx::Bitmap(BITMAP_PILL_OFF_ID));

        statusText.setColor(mainColor);
        setPointText.setColor(mainColor);
        lineProgressOutputPainter.setColor(mainColor);

        tempCirclePainter.setColor(mainColor);
        setPointCirclePainter.setColor(setPointColor);

        knob.setColors(2);
    }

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
    if (powerToggle.getState() == true)
    {
        badgeOn.setVisible(false);
        invalidate();
    }
    else
    {
        badgeOn.setVisible(true);
        invalidate();
    }
}