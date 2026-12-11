#ifndef SLIDEKNOB_HPP
#define SLIDEKNOB_HPP

#include <gui_generated/containers/slideKnobBase.hpp>
#include <images/BitmapDatabase.hpp>

class slideKnob : public slideKnobBase
{
public:
    slideKnob();
    virtual ~slideKnob() {}

    virtual void initialize();

    virtual void setColors(uint8_t channel);

protected:
};

#endif // SLIDEKNOB_HPP
