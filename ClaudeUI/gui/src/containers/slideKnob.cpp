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
}