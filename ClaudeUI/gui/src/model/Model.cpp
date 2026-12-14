#include <gui/model/Model.hpp>
#include <gui/model/ModelListener.hpp>

namespace
{
    const float AMBIENT_TEMP = 20.0f;
    const uint8_t TICKS_PER_SAMPLE = 60; // 60 Hz tick -> ~1 Hz sample
}

Model::Model()
    : modelListener(0)
    , channel1(60.0f, AMBIENT_TEMP, false, true)
    , channel2(80.0f, AMBIENT_TEMP, false, false)
    , tickCounter(0)
{

}

Channel& Model::channel(uint8_t id)
{
    return (id == 1) ? channel1 : channel2;
}

void Model::tick()
{
    if (++tickCounter < TICKS_PER_SAMPLE)
    {
        return;
    }
    tickCounter = 0;

    // ~1 Hz temperature sample
    if (channel1.on)
    {
        channel1.currentTemp += (channel1.setpoint - channel1.currentTemp) * 0.05f;
    }
    else
    {
        channel1.currentTemp += (AMBIENT_TEMP - channel1.currentTemp) * 0.02f;
    }

    if (channel2.on)
    {
        channel2.currentTemp += (channel2.setpoint - channel2.currentTemp) * 0.05f;
    }
    else
    {
        channel2.currentTemp += (AMBIENT_TEMP - channel2.currentTemp) * 0.02f;
    }

    if (modelListener)
    {
        modelListener->onModelTick();
    }
}
