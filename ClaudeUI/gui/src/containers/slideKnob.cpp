#include <gui/containers/slideKnob.hpp>

slideKnob::slideKnob()
{

}

void slideKnob::initialize()
{
    slideKnobBase::initialize();
}

void slideKnob::setColors(uint8_t channel)
{
    if (channel == 2)
    {
        pressedImg.setBitmap(touchgfx::Bitmap(BITMAP_KNOB_GREEN_ID));
        unPressedImg.setBitmap(touchgfx::Bitmap(BITMAP_KNOB_GREEN_PRESSED_ID));
    }
    else if (channel == 0)
    {
        // 0 = powered off: grey knob, same for either channel
        pressedImg.setBitmap(touchgfx::Bitmap(BITMAP_KNOB_OFF_ID));
        unPressedImg.setBitmap(touchgfx::Bitmap(BITMAP_KNOB_OFF_PRESSED_ID));
    }
    else
    {
        pressedImg.setBitmap(touchgfx::Bitmap(BITMAP_KNOB_AMBER_ID));
        unPressedImg.setBitmap(touchgfx::Bitmap(BITMAP_KNOB_AMBER_PRESSED_ID));
    }
}