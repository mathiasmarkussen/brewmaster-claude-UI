#include <gui/containers/slideKnob.hpp>

slideKnob::slideKnob()
    : isPressed(false)
{
    // The knob is the touch target for sliding; events are delivered in
    // widget-local coordinates and converted to global in reportPosition().
    setTouchable(true);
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

void slideKnob::handleClickEvent(const touchgfx::ClickEvent& event)
{
    switch (event.getType())
    {
        case touchgfx::ClickEvent::PRESSED:
            if (!isPressed)
            {
                setPressed(true);
                reportPosition(event.getX(), event.getY());
            }
            break;

        case touchgfx::ClickEvent::RELEASED:
        case touchgfx::ClickEvent::CANCEL:
            if (isPressed)
            {
                setPressed(false);
            }
            break;

        default:
            break;
    }
}

void slideKnob::handleDragEvent(const touchgfx::DragEvent& event)
{
    // A drag implies the knob is engaged; setPressed() is idempotent.
    setPressed(true);
    reportPosition(event.getNewX(), event.getNewY());
}

void slideKnob::setPressed(bool pressed)
{
    if (isPressed == pressed)
    {
        return;
    }
    isPressed = pressed;

    // Naming inherited from the generated code: while the knob is engaged
    // the larger 78x78 image (unPressedImg) is shown, at rest the smaller
    // 68x68 image (pressedImg).
    unPressedImg.setVisible(pressed);
    pressedImg.setVisible(!pressed);
    invalidate();
}

void slideKnob::reportPosition(int16_t localX, int16_t localY)
{
    if (dragCallback.isValid())
    {
        // Events are delivered in widget-local coordinates; add the knob's
        // global position to get the touch position in screen coordinates.
        dragCallback.execute(getX() + localX, getY() + localY);
    }
}
