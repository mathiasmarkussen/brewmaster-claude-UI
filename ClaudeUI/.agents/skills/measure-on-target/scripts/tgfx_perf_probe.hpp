/*
 * TouchGFX performance probe, read and driven by tgfx_probe.py through the debugger.
 *
 * "python tgfx_probe.py install" copies this file next to TouchGFXHAL.cpp and adds the include and the
 * three calls below; "python tgfx_probe.py uninstall" removes them again. Include it in one .cpp file only.
 *
 *     void TouchGFXHAL::initialize()  { ...; tgfxPerfInit(); }
 *     bool TouchGFXHAL::beginFrame()  { const uint8_t vsyncs = getVSyncCount();
 *                                       const bool rendering = TouchGFXGeneratedHAL::beginFrame();
 *                                       tgfxPerfBeginFrame(rendering, vsyncs); return rendering; }
 *     void TouchGFXHAL::endFrame()    { TouchGFXGeneratedHAL::endFrame();
 *                                       tgfxPerfEndFrame(frameBufferUpdatedThisFrame, getMCULoadPct(), getTFTFrameBuffer()); }
 *
 * Cortex-M7 with D-cache (STM32F7, STM32H7): the debugger reads RAM, not the cache. Place tgfx_perf in RAM that
 * is not cached by defining TGFX_PERF_SECTION before the include, for example
 * #define TGFX_PERF_SECTION __attribute__((section(".DTCMRAM")))  with GCC ("install --section .DTCMRAM").
 * If that is not possible, define TGFX_PERF_DCACHE ("install --dcache") to clean the cache after each frame.
 */
#ifndef TGFX_PERF_PROBE_HPP
#define TGFX_PERF_PROBE_HPP

#include <touchgfx/Application.hpp>
#include <touchgfx/hal/HAL.hpp>
#include <touchgfx/lcd/LCD.hpp>

#ifndef TGFX_PERF_SECTION
#define TGFX_PERF_SECTION
#endif

extern "C"
{
    extern uint32_t SystemCoreClock;
    TGFX_PERF_SECTION volatile uint32_t tgfx_perf[24] = { 0x46524550u, 2u };
}

namespace
{
enum TgfxPerfField
{
    PERF_MAGIC,           // 0x46524550 ("PERF")
    PERF_VERSION,         // 2
    PERF_CPU_HZ,          // Core clock in Hz
    PERF_CONTROL,         // Debugger writes 1: reset counters, 2: redraw the whole screen once and time it. The probe writes 0 when done
    PERF_ELAPSED_US,      // Time since reset
    PERF_FRAMES,          // Frames processed since reset
    PERF_DRAWN_FRAMES,    // Frames that drew something
    PERF_LOST_FRAMES,     // Display refreshes that did not get a new frame
    PERF_RENDER_US_LAST,  // Render time of the last frame that drew something
    PERF_RENDER_US_MAX,   // Longest render time
    PERF_RENDER_US_SUM,   // Sum of render times of frames that drew something
    PERF_BUSY_US_SUM,     // Sum of the time of all frames, also those that drew nothing
    PERF_MCU_LOAD_PCT,    // HAL::getMCULoadPct(), valid only when MCU load calculation is enabled
    PERF_MAX_VSYNCS,      // Most display refreshes for one frame; 1 means no frame was lost
    PERF_VSYNCS,          // Display refreshes since reset
    PERF_COMMAND,         // Written by the debugger, read and cleared by the application, for example in Model::tick()
    PERF_FB_ADDRESS,      // Address of the framebuffer shown on the display
    PERF_FB_WIDTH,        // Framebuffer width in pixels
    PERF_FB_HEIGHT,       // Framebuffer height in pixels
    PERF_FB_FORMAT,       // touchgfx::Bitmap::BitmapFormat: 0 RGB565, 1 RGB888, 2 ARGB8888
    PERF_FB_STRIDE,       // Bytes per framebuffer line
    PERF_FULL_REDRAW_US,  // Render time of the last full-screen redraw requested with PERF_CONTROL = 2
    PERF_FULL_REDRAWS     // Number of full-screen redraws timed, never reset
};

const uint32_t PERF_CONTROL_RESET = 1u;
const uint32_t PERF_CONTROL_FULL_REDRAW = 2u;

volatile uint32_t* const TGFX_DEMCR = reinterpret_cast<volatile uint32_t*>(0xE000EDFCu);
volatile uint32_t* const TGFX_DWT_CTRL = reinterpret_cast<volatile uint32_t*>(0xE0001000u);
volatile uint32_t* const TGFX_DWT_CYCCNT = reinterpret_cast<volatile uint32_t*>(0xE0001004u);
volatile uint32_t* const TGFX_DWT_LAR = reinterpret_cast<volatile uint32_t*>(0xE0001FB0u);

uint32_t tgfxPerfCyclesPerUs = 1;
uint32_t tgfxPerfLastCycles = 0;
uint32_t tgfxPerfFrameStartCycles = 0;
bool tgfxPerfFrameActive = false;
bool tgfxPerfFullRedrawActive = false;

void tgfxPerfInit()
{
    *TGFX_DEMCR |= 1u << 24;     // TRCENA
    *TGFX_DWT_LAR = 0xC5ACCE55u; // Unlocks the DWT on Cortex-M7, ignored elsewhere
    *TGFX_DWT_CTRL |= 1u;        // CYCCNTENA
    tgfxPerfCyclesPerUs = SystemCoreClock / 1000000u;
    if (tgfxPerfCyclesPerUs == 0)
    {
        tgfxPerfCyclesPerUs = 1;
    }
    tgfx_perf[PERF_CPU_HZ] = SystemCoreClock;
    tgfx_perf[PERF_FB_WIDTH] = touchgfx::HAL::FRAME_BUFFER_WIDTH;
    tgfx_perf[PERF_FB_HEIGHT] = touchgfx::HAL::FRAME_BUFFER_HEIGHT;
    tgfx_perf[PERF_FB_FORMAT] = touchgfx::HAL::lcd().framebufferFormat();
    tgfx_perf[PERF_FB_STRIDE] = touchgfx::HAL::lcd().framebufferStride();
    tgfxPerfLastCycles = *TGFX_DWT_CYCCNT;
}

void tgfxPerfBeginFrame(bool rendering, uint8_t vsyncs)
{
    const uint32_t now = *TGFX_DWT_CYCCNT;
    if (tgfx_perf[PERF_CONTROL] == PERF_CONTROL_RESET)
    {
        for (int i = PERF_ELAPSED_US; i <= PERF_VSYNCS; i++)
        {
            tgfx_perf[i] = 0;
        }
        tgfx_perf[PERF_CONTROL] = 0;
    }
    tgfx_perf[PERF_ELAPSED_US] += (now - tgfxPerfLastCycles) / tgfxPerfCyclesPerUs;
    tgfxPerfLastCycles = now;
    if (!rendering)
    {
        return;
    }
    tgfx_perf[PERF_FRAMES]++;
    tgfx_perf[PERF_VSYNCS] += vsyncs;
    if (vsyncs > 1)
    {
        tgfx_perf[PERF_LOST_FRAMES] += vsyncs - 1u;
    }
    if (vsyncs > tgfx_perf[PERF_MAX_VSYNCS])
    {
        tgfx_perf[PERF_MAX_VSYNCS] = vsyncs;
    }
    if (tgfx_perf[PERF_CONTROL] == PERF_CONTROL_FULL_REDRAW && !tgfxPerfFullRedrawActive)
    {
        // Survives the clearing of invalidated areas at the start of the frame, and is drawn in this frame
        touchgfx::Application::getInstance()->requestRedraw();
        tgfxPerfFullRedrawActive = true;
    }
    tgfxPerfFrameStartCycles = now;
    tgfxPerfFrameActive = true;
}

void tgfxPerfEndFrame(bool drewSomething, uint8_t mcuLoadPct, const uint16_t* displayedFrameBuffer)
{
    if (!tgfxPerfFrameActive)
    {
        return;
    }
    tgfxPerfFrameActive = false;
    const uint32_t us = (*TGFX_DWT_CYCCNT - tgfxPerfFrameStartCycles) / tgfxPerfCyclesPerUs;
    tgfx_perf[PERF_BUSY_US_SUM] += us;
    if (drewSomething)
    {
        tgfx_perf[PERF_DRAWN_FRAMES]++;
        tgfx_perf[PERF_RENDER_US_LAST] = us;
        tgfx_perf[PERF_RENDER_US_SUM] += us;
        if (us > tgfx_perf[PERF_RENDER_US_MAX])
        {
            tgfx_perf[PERF_RENDER_US_MAX] = us;
        }
    }
    if (tgfxPerfFullRedrawActive)
    {
        tgfxPerfFullRedrawActive = false;
        tgfx_perf[PERF_FULL_REDRAW_US] = us;
        tgfx_perf[PERF_FULL_REDRAWS]++;
        tgfx_perf[PERF_CONTROL] = 0;
    }
    tgfx_perf[PERF_MCU_LOAD_PCT] = mcuLoadPct;
    tgfx_perf[PERF_FB_ADDRESS] = reinterpret_cast<uint32_t>(displayedFrameBuffer);
#ifdef TGFX_PERF_DCACHE
    // Clean and invalidate tgfx_perf in the D-cache (SCB->DCCIMVAC, 32-byte lines), so the debugger sees the
    // values and its writes reach the CPU in the next frame
    volatile uint32_t* const dccimvac = reinterpret_cast<volatile uint32_t*>(0xE000EF70u);
    const uint32_t end = reinterpret_cast<uint32_t>(tgfx_perf + 24);
    __asm volatile("dsb" ::: "memory");
    for (uint32_t line = reinterpret_cast<uint32_t>(tgfx_perf) & ~31u; line < end; line += 32u)
    {
        *dccimvac = line;
    }
    __asm volatile("dsb" ::: "memory");
    __asm volatile("isb" ::: "memory");
#endif
}
} // namespace

#endif // TGFX_PERF_PROBE_HPP
