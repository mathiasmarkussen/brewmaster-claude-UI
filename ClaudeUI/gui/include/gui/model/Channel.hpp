#ifndef CHANNEL_HPP
#define CHANNEL_HPP

/**
 * State of a single temperature channel.
 *
 * The temperature simulation runs at ~1 Hz (see Model::tick()) and moves
 * currentTemp toward setpoint while the channel is on.
 */
struct Channel
{
    float setpoint;      ///< Target temperature (deg C)
    float currentTemp;   ///< Simulated current temperature (deg C)
    bool on;             ///< True while the channel is heating

    Channel(float initialSetpoint = 20.0f, float initialTemp = 20.0f, bool initialOn = false)
        : setpoint(initialSetpoint), currentTemp(initialTemp), on(initialOn)
    {
    }
};

#endif // CHANNEL_HPP
