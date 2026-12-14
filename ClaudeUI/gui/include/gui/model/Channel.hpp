#ifndef CHANNEL_HPP
#define CHANNEL_HPP

/**
 * State of a single temperature channel.
 *
 * The temperature simulation runs at ~1 Hz (see Model::tick()) and moves
 * currentTemp toward setpoint while the channel is on.
 */

/// Operating state of a channel.
enum class ChannelState
{
    Idle,     ///< Channel is off, no heating
    Heating   ///< Channel is actively heating
};

struct Channel
{
    float setpoint;      ///< Target temperature (deg C)
    float currentTemp;   ///< Simulated current temperature (deg C)
    bool on;             ///< True while the channel is heating
    bool probeConnected; ///< True while a temperature probe is connected
    ChannelState state;  ///< Operating state of the channel
    float power;         ///< Heater power output (0-100 %)

    Channel(float initialSetpoint = 20.0f, float initialTemp = 20.0f, bool initialOn = false,
            bool initialProbeConnected = true, ChannelState initialState = ChannelState::Idle,
            float initialPower = 0.0f)
        : setpoint(initialSetpoint), currentTemp(initialTemp), on(initialOn),
          probeConnected(initialProbeConnected), state(initialState), power(initialPower)
    {
    }
};

#endif // CHANNEL_HPP
