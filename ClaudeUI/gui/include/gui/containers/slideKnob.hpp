#ifndef SLIDEKNOB_HPP
#define SLIDEKNOB_HPP

#include <gui_generated/containers/slideKnobBase.hpp>
#include <images/BitmapDatabase.hpp>
#include <touchgfx/Callback.hpp>

class channelControls;

class slideKnob : public slideKnobBase
{
public:
    slideKnob();
    virtual ~slideKnob() {}

    virtual void initialize();

    virtual void setColors(uint8_t channel);

    /**
     * Registers the parent's drag handler. The callback is invoked with the
     * touch position in global (screen) coordinates whenever the knob is
     * pressed or moved, so the parent can convert the position to a setpoint.
     */
    void setDragCallback(const touchgfx::Callback<channelControls, int16_t, int16_t>& callback)
    {
        dragCallback = callback;
    }

protected:
    virtual void handleClickEvent(const touchgfx::ClickEvent& event);
    virtual void handleDragEvent(const touchgfx::DragEvent& event);

    void setPressed(bool pressed);
    void reportPosition(int16_t localX, int16_t localY);

    touchgfx::Callback<channelControls, int16_t, int16_t> dragCallback;
    bool isPressed;
};

#endif // SLIDEKNOB_HPP
