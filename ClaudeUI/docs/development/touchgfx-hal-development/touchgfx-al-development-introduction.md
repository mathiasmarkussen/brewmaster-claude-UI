# TouchGFX AL Development Introduction

*(Figure: Project activity)*

The TouchGFX Abstraction Layer (AL), in a TouchGFX application, is the software component that sits between the Board Initialization Code,
developed during the Board Bring-Up phase, and the TouchGFX Engine. Its main task is to tie together the Engine with the underlying hardware
and operating system. This is done by abstracting the specifics of the underlying hardware and OS such that it can be treated in a unified way
by the Engine.

The AL consists of two different parts, the Hardware Abstraction Layer (HAL) and the Operating System Abstraction Layer (OSAL).

*(Figure: Project component)*

In this section you will get a general introduction to the principles and responsibilities of the abstraction layer and how it interacts
with the TouchGFX Engine.

You will also get an introduction to the TouchGFX Generator. The TouchGFX Generator, a part of X-CUBE-TOUCHGFX, is _the_ primary tool for
the creation of the Abstraction Layer. It is an STM32CubeMX Additional-Software component that helps developers configure the TouchGFX AL to run
on their hardware platform. Based on existing STM32CubeMX settings and user inputs, TouchGFX Generator will generate the files required
to configure a working TouchGFX application. They include files for TouchGFX HAL, TouchGFX OSAL and TouchGFX Configuration.

In the following sections you will get an understanding of the general architecture of the TouchGFX AL. You will also find a *User Guide*
on how to use TouchGFX Generator inside STM32CubeMX. Useful scenarios are also shown to help you with common use cases.

- [Enabling Touchgfx Generator](generator-how-to/enabling-touchgfx-generator.md)
- [Generating Code](generator-how-to/generating-code.md)
- [Modifying Generated Behavior](generator-how-to/modifying-generated-behavior.md)
- [TouchGFX AL Configuration](generator-how-to/touchgfx-al-configuration.md)
- [Additional Features](generator-how-to/touchgfx-al-configuration/additional-features.md)
- [Display](generator-how-to/touchgfx-al-configuration/display.md)
- [Driver](generator-how-to/touchgfx-al-configuration/driver.md)
- [Video Decoding](generator-how-to/touchgfx-al-configuration/video-decoding.md)
- [TouchGFX Designer Project](generator-how-to/touchgfx-designer-project.md)
- [Upgrading Project](generator-how-to/upgrading-projects.md)
- [Real Time Operating System](scenarios/scenarios-configure-rtos.md)
- [MIPI-DSI Command Mode](scenarios/scenarios-dsi-command-mode.md)
- [MIPI-DSI Video Mode](scenarios/scenarios-dsi-video-mode.md)
- [FMC Display Interface](scenarios/scenarios-fmc.md)
- [Hybrid Double Buffering](scenarios/scenarios-hybrid-buffering.md)
- [LTDC Display Interface](scenarios/scenarios-ltdc-parallel-rgb.md)
- [Performance Measurement](scenarios/scenarios-measure-performance.md)
- [SPI Display Interface](scenarios/scenarios-spi.md)
- [Video Decoding](scenarios/scenarios-video-decoding.md)
- [Abstraction Layer Architecture](touchgfx-architecture.md)

## Responsibilities of the Abstraction Layer

As explaned in the [Main Loop](../../basic-concepts/rendering.md) section in the Basic Concepts chapter, the TouchGFX Engine has a main loop that performs three basic steps.

1. Collect input (Touch coordinates, Buttons)
2. Update the Scene Model
3. Render the Scene Model to the Framebuffer

These three steps ensure the main responsibility of the TouchGFX engine, which is to update the framebuffer to reflect the current state of the application.

The actual transfer of framebuffer data to the display as well as the collection of external input is not directly handled by the engine, but instead delegated from the engine to the TouchGFX AL.

The main loop will continuously update the framebuffer(s) over and over again. This process must be synchronized with the actual update frequency and readyness of the display to ensure that all frames will be transferred and displayed correctly on the display. If no synchronization takes place the main loop will continuously update and potentionally overwrite the framebuffer(s) before it has been transferred. This synchronization is the responsibility of the AL.

The TouchGFX AL also has the responsibility of controlling the framebuffer memory area and the access to it. This means that all accesses of the framebuffer will go through the AL.

To detail, the responsibilities of the TouchGFX AL are:

| Responsibility | Description |
| ---- | ---- |
| Synchronize TouchGFX Engine main loop with display transfer | When the next frame has been calculated and rendered in the available framebuffer, the engine main loop must be halted to make sure that it does not overwrite the newly assembled framebuffer before it has been transferred to the display. |
| Report touch and physical button events  | Sample if a touch event has occurred and the corresponding coordinates hereof. Sample whether or not any physical button or similar has been activated. Report these events to the engine. Note that other external events are to be propagated to the TouchGFX application through a different mechanism. Read more on this in the section on [backend communication](../ui-development/touchgfx-engine-features/backend-communication.md).  |
| Synchronize framebuffer access | The framebuffer memory is the responsibility of the TouchGFX AL and since it can be accessed by different actors, like the main loop thread and the DMA, TouchGFX AL must offer a way to protect this memory. |
| Report the next available framebuffer area   | The AL must be able to answer which part of the current framebuffer can be updated next. In a standard two framebuffer setup, this will always be the complete framebuffer, since in that case you always have one entire framebuffer dedicated for rendering and one for transferring to the display. In a one or partial framebuffer setup this is more complex.   |
| Perform render operations | While rendering the scene model, the engine main loop will ask the AL to render parts hereof. A specific TouchGFX AL implementation will utilize the underlying hardware to render graphics primitives. One example is rendering bitmaps on MCUs with the Chrom-ART graphics accelarator. TouchGFX comes with optimized rendering methods built-in for all available platforms, so no need to customize this. |
| Handle framebuffer transfer to display  | The engine informs the AL which part of which framebuffer must be transferred. The AL should initiate this transfer making sure that the pixels eventually end up on the physical display. |

Since TouchGFX AL is a passive software module, not having its own thread or similar, it must perform its actions through certain hooks (functions) called from the TouchGFX Engine main loop or through interrupts.

The available set of hooks and interrupts are depicted below.

*(Figure: Available hooks and interrupts)*

It is up to the AL developer to implement these hooks so that the responsibilities of the AL are covered given the underlying hardware and operating system. If the AL developer needs other means to support the  responsibilities, the developer can setup interrupts to activate at certain points. Examples of this is LTDC vertical synchronization interrupt and a hardware timer. The *I1: Display ready* interrupt is an example of a vertical synchronization interrupt. Note that the setup of these interrupts is considered a part of the AL development.

## Example setup: Two framebuffers - MCU with LTDC

One common setup is having two framebuffers with an MCU with LTDC. The AL actions for each hook will in this setup most often be as follows.

Setup the AL to react to the LTDC VSYNC interrupt such that I1 is executed each time the display is ready to receive a new frame. This is used to synchronize the main loop with the display.

| Hooks and Interrupts | Actions |
| ---- | ---- |
| I1: Display ready | Setup the LTDC VSYNC interrupt to trigger this. Unblock the main loop and initiate framebuffer transfer of the framebuffer prepared in previous frame |
| H1: Report touch and physical button events | Return any information on touch events or physical button clicks |
| H2: Get next available framebuffer area | Using the double buffer setup simply return the entire framebuffer area of the framebuffer not currently being transferred to the display |
| H3: Perform render operations | Depends on the capabilities of the MCU. Perform the hardware assisted render operations and software fallback for the rest |
| H4: Rendering of area complete | No action |
| H5: Rendering done | Block the main loop |

This setup gives the following execution flow:

*(Figure: Execution flow in setup with two framebuffers and an MCU with LTDC)*

This describes the overall design of the AL for this setup. The following sections goes into depth on how to implement Abstraction Layers.
