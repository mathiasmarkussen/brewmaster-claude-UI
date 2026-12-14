#ifndef MODEL_HPP
#define MODEL_HPP

#include <stdint.h>

#include <gui/model/Channel.hpp>

class ModelListener;

class Model
{
public:
    Model();

    void bind(ModelListener* listener)
    {
        modelListener = listener;
    }

    /**
     * Channel ids: 1 (amber), 2 (green).
     */
    Channel& channel(uint8_t id);

    void tick();

protected:
    ModelListener* modelListener;

    Channel channel1;
    Channel channel2;

    /** Accumulates 60 Hz ticks; a temperature sample is taken every ~60 ticks (~1 Hz). */
    uint8_t tickCounter;
};

#endif // MODEL_HPP
