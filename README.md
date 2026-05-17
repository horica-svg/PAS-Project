# Procedural Modelling of Cities

## This repository contains the code for my implementation according to the paper "Procedural Modelling of Cities" by Parish & Muller.

## The Paper

The paper can be found [here](https://www.researchgate.net/publication/220722489_Procedural_Modelling_of_Cities).

## My Implementation

The implementation is done in Python and uses PyOpenGL for rendering.
The code is organized into several classes, each responsible for a specific aspect of the city generation process.

### Roads

The road system is generated using L-systems, a type of formal grammar that can be used to model the growth processes of plants and other organisms. In this case, it is used to create a hierarchical road network.

### Buildings

The building generation is based on a set of rules that define how buildings are placed along the roads. The buildings are generated using a combination of procedural techniques and randomization to create a diverse and realistic cityscape.

### Rendering

The rendering is done using PyOpenGL, which allows for real-time visualization of the generated city. The roads and buildings are rendered as simple geometric shapes, and the camera can be moved around to explore the city from different angles.

### Limitations

The implementation is a simplified version of the original paper and does not include all the features described in the paper. For example, the implementation only includes the New York street layout. Additionally,the building generation is not as detailed as in the original paper, and the rendering is done using simple geometric shapes rather than more complex models.
