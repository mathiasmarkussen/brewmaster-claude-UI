# Development Introduction

This section contains information on how to develop a TouchGFX application including, structure, workflow and tools.

- [Board Bring Up Introduction](board-bring-up/board-introduction.md)
- [1. Create Project](board-bring-up/how-to/01-create-project.md)
- [2. CPU Running](board-bring-up/how-to/02-cpu-running.md)
- [3. Display with framebuffer in internal RAM](board-bring-up/how-to/03-display-internal.md)
- [4. External RAM](board-bring-up/how-to/04-enable-external-ram.md)
- [5. Display with framebuffer in external RAM](board-bring-up/how-to/05-display-external.md)
- [6. External addressable flash](board-bring-up/how-to/06-flash-external-addressable.md)
- [7. External flash in block mode](board-bring-up/how-to/07-flash-external-nonaddressable.md)
- [8. Hardware acceleration](board-bring-up/how-to/08-hardware-acceleration.md)
- [9. Touch Controller](board-bring-up/how-to/09-touch-controller.md)
- [10. Physical Buttons](board-bring-up/how-to/10-physical-buttons.md)
- [11. Flash Loader](board-bring-up/how-to/11-flash-loader.md)
- [Display](hardware-selection/hardware-components/hardware-selection-display.md)
- [External Memories](hardware-selection/hardware-components/hardware-selection-external-memories.md)
- [MCU](hardware-selection/hardware-components/hardware-selection-mcu.md)
- [Hardware Selection Introduction](hardware-selection/hardware-selection-introduction.md)
- [Preliminary Considerations](hardware-selection/preliminary-considerations.md)
- [Adding files to STM32CubeMX project](scenarios/adding-files-to-stm32cubemx-projet.md)
- [CMake as build system](scenarios/cmake-as-build-system.md)
- [Converting a Keil compiler 5 project to Keil compiler 6](scenarios/converting-keil5-project-to-keil6.md)
- [External Events as Triggers](scenarios/example-gpio.md)
- [Flash-limited GUI development](scenarios/flash-limited-gui-development.md)
- [Using Non-Memory Mapped Flash for Font Data](scenarios/fonts-in-unmapped-flash.md)
- [Lowering Memory Usage with Partial Framebuffer](scenarios/lowering-memory-usage-with-partial-framebuffer.md)
- [Running graphics from external RAM](scenarios/running-graphics-from-external-ram.md)
- [Running graphics on STM32H7R7 & S7](scenarios/running-graphics-on-stm32h7r.md)
- [Running without an RTOS on a TouchGFX Board Setup](scenarios/running-without-rtos.md)
- [Changing the Pixel Format of an Application](scenarios/scenarios-change-pixelformat-bpp.md)
- [Creating a TouchGFX Board Setup](scenarios/scenarios-create-at.md)
- [Selecting External Flash Asset Banks](scenarios/selecting-external-flash-asset-banks.md)
- [TouchGFX on NeoChrom/NeoChromVG](scenarios/touchgfx-on-gpu2d.md)
- [TouchGFX on Low Cost Hardware](scenarios/touchgfx-on-lowcost-hardware.md)
- [Using TouchGFX with STM32CubeMX2](scenarios/touchgfx-with-mx2.md)
- [Using Non-Memory Mapped Flash for Storing Images](scenarios/using-non-memory-mapped-flash.md)
- [Using Serial Flash for images and fonts](scenarios/using-serial-flash.md)
- [Enabling Touchgfx Generator](touchgfx-hal-development/generator-how-to/enabling-touchgfx-generator.md)
- [Generating Code](touchgfx-hal-development/generator-how-to/generating-code.md)
- [Modifying Generated Behavior](touchgfx-hal-development/generator-how-to/modifying-generated-behavior.md)
- [TouchGFX AL Configuration](touchgfx-hal-development/generator-how-to/touchgfx-al-configuration.md)
- [Additional Features](touchgfx-hal-development/generator-how-to/touchgfx-al-configuration/additional-features.md)
- [Display](touchgfx-hal-development/generator-how-to/touchgfx-al-configuration/display.md)
- [Driver](touchgfx-hal-development/generator-how-to/touchgfx-al-configuration/driver.md)
- [Video Decoding](touchgfx-hal-development/generator-how-to/touchgfx-al-configuration/video-decoding.md)
- [TouchGFX Designer Project](touchgfx-hal-development/generator-how-to/touchgfx-designer-project.md)
- [Upgrading Project](touchgfx-hal-development/generator-how-to/upgrading-projects.md)
- [Real Time Operating System](touchgfx-hal-development/scenarios/scenarios-configure-rtos.md)
- [MIPI-DSI Command Mode](touchgfx-hal-development/scenarios/scenarios-dsi-command-mode.md)
- [MIPI-DSI Video Mode](touchgfx-hal-development/scenarios/scenarios-dsi-video-mode.md)
- [FMC Display Interface](touchgfx-hal-development/scenarios/scenarios-fmc.md)
- [Hybrid Double Buffering](touchgfx-hal-development/scenarios/scenarios-hybrid-buffering.md)
- [LTDC Display Interface](touchgfx-hal-development/scenarios/scenarios-ltdc-parallel-rgb.md)
- [Performance Measurement](touchgfx-hal-development/scenarios/scenarios-measure-performance.md)
- [SPI Display Interface](touchgfx-hal-development/scenarios/scenarios-spi.md)
- [Video Decoding](touchgfx-hal-development/scenarios/scenarios-video-decoding.md)
- [TouchGFX AL Development Introduction](touchgfx-hal-development/touchgfx-al-development-introduction.md)
- [Abstraction Layer Architecture](touchgfx-hal-development/touchgfx-architecture.md)
- [Canvas View](ui-development/designer-user-guide/canvas-view.md)
- [Config View](ui-development/designer-user-guide/config-view.md)
- [File Menu](ui-development/designer-user-guide/file-menu.md)
- [Images View](ui-development/designer-user-guide/images-view.md)
- [Custom Container Import & Export](ui-development/designer-user-guide/import-export/custom-container-import-export.md)
- [Interactions](ui-development/designer-user-guide/interactions-view.md)
- [Main Window](ui-development/designer-user-guide/main-window.md)
- [Settings Windows](ui-development/designer-user-guide/settings-windows.md)
- [Lobby](ui-development/designer-user-guide/startup-window.md)
- [Texts View](ui-development/designer-user-guide/texts-view.md)
- [Achieving Better Performance with Cacheable Container](ui-development/scenarios/achieving-better-performance-with-cacheable-container.md)
- [Creating Dynamic L8 Images](ui-development/scenarios/creating-dynamic-l8-images.md)
- [Loading Images at Runtime](ui-development/scenarios/loading-images-at-runtime.md)
- [Using the L8 Image Format to Reduce Memory Consumption](ui-development/scenarios/using-the-l8-image-format-to-reduce-memory-consumption.md)
- [Code Structure](ui-development/software-architecture/code-structure.md)
- [Model-View-Presenter Design Pattern](ui-development/software-architecture/model-view-presenter-design-pattern.md)
- [The Screen Concept](ui-development/software-architecture/screen-definition-and-mvp.md)
- [Animation Storage](ui-development/touchgfx-engine-features/animation-storage.md)
- [Backend Communication](ui-development/touchgfx-engine-features/backend-communication.md)
- [Caching Bitmaps](ui-development/touchgfx-engine-features/caching-bitmaps.md)
- [Canvas Widgets](ui-development/touchgfx-engine-features/canvas-widgets.md)
- [Custom Containers](ui-development/touchgfx-engine-features/custom-containers.md)
- [Custom Triggers and Actions](ui-development/touchgfx-engine-features/custom-triggers-and-actions.md)
- [Custom Widgets](ui-development/touchgfx-engine-features/custom-widgets.md)
- [Dynamic Bitmaps](ui-development/touchgfx-engine-features/dynamic-bitmaps.md)
- [Font Caching](ui-development/touchgfx-engine-features/font-cache.md)
- [Bitmap Font Compression](ui-development/touchgfx-engine-features/font-compression.md)
- [Image Compression](ui-development/touchgfx-engine-features/image-compression.md)
- [Image Formats](ui-development/touchgfx-engine-features/image-formats.md)
- [Languages and Characters](ui-development/touchgfx-engine-features/languages-and-characters.md)
- [Mixins](ui-development/touchgfx-engine-features/mixins.md)
- [Position and size](ui-development/touchgfx-engine-features/position-size.md)
- [Screen Transitions](ui-development/touchgfx-engine-features/screen-transitions.md)
- [SVG](ui-development/touchgfx-engine-features/svg.md)
- [Texts and Fonts](ui-development/touchgfx-engine-features/texts-and-fonts.md)
- [Binary Fonts](ui-development/touchgfx-engine-features/using-binary-fonts.md)
- [Binary Translations](ui-development/touchgfx-engine-features/using-binary-translations.md)
- [Vector Fonts](ui-development/touchgfx-engine-features/vector-fonts.md)
- [MJPEG Video](ui-development/touchgfx-engine-features/video.md)
- [Button With Icon](ui-development/ui-components/buttons/button-with-icon.md)
- [Button With Label](ui-development/ui-components/buttons/button-with-label.md)
- [Button](ui-development/ui-components/buttons/button.md)
- [Flex Button](ui-development/ui-components/buttons/flex-button.md)
- [Radio Button](ui-development/ui-components/buttons/radio-button.md)
- [Repeat Button](ui-development/ui-components/buttons/repeat-button.md)
- [Toggle Button](ui-development/ui-components/buttons/toggle-button.md)
- [Container](ui-development/ui-components/containers/container.md)
- [List Layout](ui-development/ui-components/containers/list-layout.md)
- [Modal Window](ui-development/ui-components/containers/modal-window.md)
- [Scroll List](ui-development/ui-components/containers/scroll-list.md)
- [Scroll Wheel](ui-development/ui-components/containers/scroll-wheel.md)
- [Scrollable Container](ui-development/ui-components/containers/scrollable-container.md)
- [Slide Menu](ui-development/ui-components/containers/slide-menu.md)
- [Swipe Container](ui-development/ui-components/containers/swipe-container.md)
- [General UI Component Performance](ui-development/ui-components/general-ui-component-performance.md)
- [Animated Image](ui-development/ui-components/images/animated-image.md)
- [Delta Compressed Animation](ui-development/ui-components/images/delta-compressed-animation.md)
- [Image](ui-development/ui-components/images/image.md)
- [QR Code](ui-development/ui-components/images/qr-code.md)
- [Scalable Image](ui-development/ui-components/images/scalable-image.md)
- [SVG Image](ui-development/ui-components/images/svg-image.md)
- [Texture Mapper](ui-development/ui-components/images/texture-mapper.md)
- [Tiled Image](ui-development/ui-components/images/tiled-image.md)
- [Analog Clock](ui-development/ui-components/miscellaneous/analog-clock.md)
- [Digital Clock](ui-development/ui-components/miscellaneous/digital-clock.md)
- [Dynamic Graph](ui-development/ui-components/miscellaneous/dynamic-graph.md)
- [Gauge](ui-development/ui-components/miscellaneous/gauge.md)
- [Slider](ui-development/ui-components/miscellaneous/slider.md)
- [Static Graph](ui-development/ui-components/miscellaneous/static-graph.md)
- [Text Area](ui-development/ui-components/miscellaneous/text-area.md)
- [Video](ui-development/ui-components/miscellaneous/video.md)
- [Box Progress](ui-development/ui-components/progress-indicators/box-progress.md)
- [Circle Progress](ui-development/ui-components/progress-indicators/circle-progress.md)
- [Image Progress](ui-development/ui-components/progress-indicators/image-progress.md)
- [Line Progress](ui-development/ui-components/progress-indicators/line-progress.md)
- [Text Progress](ui-development/ui-components/progress-indicators/text-progress.md)
- [Box With Border](ui-development/ui-components/shapes/box-with-border.md)
- [Box](ui-development/ui-components/shapes/box.md)
- [Circle](ui-development/ui-components/shapes/circle.md)
- [Line](ui-development/ui-components/shapes/line.md)
- [Shape](ui-development/ui-components/shapes/shape.md)
- [UI Development Introduction](ui-development/ui-development-introduction.md)
- [Compiling & Flashing](ui-development/working-with-touchgfx/compiling-and-flashing.md)
- [Debugging](ui-development/working-with-touchgfx/debugging.md)
- [Examples and Board Specific Demos](ui-development/working-with-touchgfx/examples.md)
- [Keyboard Shortcuts](ui-development/working-with-touchgfx/keyboard-shortcuts.md)
- [Multiple developers on a project](ui-development/working-with-touchgfx/multiple-developers.md)
- [Simulator](ui-development/working-with-touchgfx/simulator.md)
- [TouchGFX Stock](ui-development/working-with-touchgfx/touchgfx-stock.md)
- [Using IDEs with TouchGFX](ui-development/working-with-touchgfx/using-ides-with-touchgfx.md)
- [Widgets and Containers](ui-development/working-with-touchgfx/widgets-and-containers.md)

## Main Activities

A TouchGFX project involves a set of activities that you will be addressing during the development phase. The effort in each of them are dependent on what the goal of your project is. If you are doing a UI prototype you can use premade code for major parts of the application and thus speed up your project development by skipping most of these activities. If you are doing a full project based on a custom made board, you will be addressing each of these activities in your project.

*(Figure: A TouchGFX projects main activities)*

## Main Components

Your TouchGFX project is made up of five main software and hardware components. Each of the activities will generate one of the main component for your TouchGFX project. The TouchGFX Engine is not an output of any main activity, this is the starting point for your TouchGFX project and is available when you have downloaded and installed.

*(Figure: A TouchGFX projects main components)*

The following sections will give an overview of each of the activities and components. Each of the activities are further described in full details in this chapters remaining sections.

## Hardware Selection

This activity is the initial activity in your TouchGFX project. Selecting the hardware on which  your application will run. Deciding on which hardware components you need and what influences these have on your TouchGFX application. When you are done with this step you have a Display Board available for your TouchGFX project.

### Prototyping

If you are doing a UI prototype an STM32 Evaluation Kit will be the perfect choice to get up and running quickly. Here there are no considerations to be done about the hardware components, how to connect to the board or similar issues. In this case the Hardware Selection activity is only a matter of selecting an available STM32 Evaluation kit, which is the best match with your final product in terms of MCU performance, memory setup and display size.

### Custom Hardware

If you are creating your own hardware solution there are a lot of choices to be made and issues to consider. The section [Hardware Selection](hardware-selection/hardware-selection-introduction.md) will help you in this task, answering a lot of questions and describe how your choices influence a TouchGFX application.

Often in your project you will not have the final hardware ready before late in the project. In this case it is very common to select an STM32 Evaluation Kit that resembles your final board and use this in the first steps of UI Development. If you do not have such board, you can also start out by just using the TouchGFX Simulator that runs on your PC.

A full description of this step can be found in the [Hardware Selection](hardware-selection/hardware-selection-introduction.md) section.

## Board Bring Up

This activity is a central task to enable TouchGFX to be executed on your board. The output component is called Board Initialization Code which is a general initialization code that setup your MCU and all peripherals, preparing it for application execution. This initialization code is independent of TouchGFX, it is only handling pure hardware setup.

### STM32CubeMX

The main tool for this activity is STM32CubeMX. It helps you configuring the MCU and generate general startup code. For peripherals, such as external RAM and Display, you will add initialization code and specific peripheral drivers yourself. It is also possible to do the entire Board Initialization Code without use of STM32CubeMX, but is not recommended unless you have expert knowledge on STM32 and board bring up.

### TouchGFX Board Setups (TBSs)

If you are doing a UI Prototype or just want to try out TouchGFX you can base your application on an existing TouchGFX Board Setup (TBS) for one of the standard STM32 Evaluation Kits available in TouchGFX Designer. These include all the Board Initialization Code needed. The TBSs are based on a STM32CubeMX configuration, so it is possible for you to modify the configuration if you want to experiment or add access to more peripherals.

A full description of this step can be found in the [Board Bring Up](board-bring-up/board-introduction.md) section.

## TouchGFX AL Development

This activity is key in making the TouchGFX Engine run on top of your fully initialized Display Board (Display Board + Board Initialization Code). The output component is called TouchGFX Abstraction Layer (AL) and is a software layer that is an abstraction of your hardware and enables the TouchGFX Engine to run on your board.

### TouchGFX Generator

The main tool in this activity is TouchGFX Generator which is a STM32CubeMX plugin that allows you to configure and generate most of the TouchGFX AL code. You will most probably also write some part of the TouchGFX AL in code by yourself. The TouchGFX Generator will assist you in this step by creating empty functions for you to implement.

It is important to notice that for your TouchGFX AL to work it is important that your Board Initialization Code is done correctly and that the MCU, External RAM, Display and so on is configured correctly.

If you are doing a UI Prototype or just want to try out TouchGFX you can base your application on an existing TouchGFX Board Setup (TBS) for one of the standard STM32 Evaluation Kits available in TouchGFX Designer. This includes all the TouchGFX AL code you need. The TBSs are based on a STM32CubeMX and TouchGFX Generator configuration, so it is possible for you to modify the configuration if you want to experiment later on.

A full description of this step can be found in the [TouchGFX AL Development](touchgfx-hal-development/touchgfx-al-development-introduction.md) section.

## UI Development

This activity is where you probably will spend most of your project development time. Here you will create the User Interface code that will make up the visible part of your TouchGFX project, the component which is called the TouchGFX UI Application.

### TouchGFX Designer

The main tools in this activity are TouchGFX Designer and your favorite IDE or text editor. In TouchGFX Designer you will setup, design and create the screens in your application and generate main parts of the UI Application as C++ code. For the application logic (handling events, communicating with the non-UI part of the system) you will use an IDE or text editor to write C++ code, that coexists and interacts with the generated code from TouchGFX Designer.

### TouchGFX Board Setups

If you are doing a UI Prototype or just want to try out TouchGFX and do not want to spend time doing the other activities, you can either base your application on the PC based TouchGFX Simulator or you can use one of the existing TouchGFX Board Setup (TBS) for one of the standard STM32 Evaluation Kits. In any case you are ready to start developing your UI Application right away.

### Demos and Examples

If you just want something to run or want to be inspired you can select one of the TouchGFX demos or examples which can be found when creating a new project in TouchGFX Designer. IF you do so, nothing has to be done, just compile, flash and run.

### Custom Hardware

If you have already done all the other activities and thus have a running board ready for a TouchGFX Application you can either start from scratch or select one of the examples or demo. If the resolutions of your custom board and the example match then they should run on your custom board as well.

A full description of this step can be found in the [UI Development](ui-development/ui-development-introduction.md) section.

## Workflow

As you can see TouchGFX development involves a lot of activites and tools. It is, however, important to notice that you do not need to do them all at once, and you do not necessarily need your Display Board, Board Initialization Code and TouchGFX AL before starting your UI development. This can be done using STM32 Evaluation Kits or the TouchGFX Simulator.

*(Figure: TouchGFX Designer workflow)*

### Generated Code and User Code

In each of the three software activities, Board Bring Up, TouchGFX AL Development and UI Development, you will use tools that generate code for you. Common for these tools is that they do not generate all the code you need, you will be adding user written code to the project as well. For all three tools you can go back and forth between using the tool and writing code. The generated code and the user code are independent and can be updated separately.

Sometimes you will also be switching back and forth between the activities and thus using different tools. This is often the case when doing TouchGFX AL Development, where you have a very simple TouchGFX UI to test your TouchGFX AL. There is, however, no problem shifting between activities, as the tools, the generate code and your user code coexists and can be updated without any problem.

### Change of Compiler/IDE

During the activities you will have to compile your code for your target board. The compilers supported by TouchGFX are IAR, ARMCC, ARMCLANG and GCC(STM32CubeIDE). The toolchain selected for your TouchGFX project is configured in STM32CubeMX, so if you want to change it you should open the TouchGFX project .ioc file in STM32CubeMX and change the toolchain setting.
When selecting an TouchGFX Board Setup (TBS) in TouchGFX Designer it will have one toolchain preselected, so you will only find a project file for one of the toolchains. As the TBS comes with an .ioc as well, you can open it and change the toolchain to match your needs.
