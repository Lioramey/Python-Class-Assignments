# Day 06 – Code Review and Extending My Differential Equation Visualizer

## About the Assignment

For this assignment, I was asked to review two other students' GitHub repositories, open issues with suggestions for improvement, and extend my previous Python application with a new feature.

I used ChatGPT to help me understand the code, identify possible improvements, and implement a new feature in my own differential equation visualizer.

## Part 1 – Reviewing Other Students' Projects

### 1. Shir Zivav – Neuron Activity Simulator

**Repository:** https://github.com/ShirZivav/python-course-assignments

I looked at Shir's neuron activity simulator, which uses a Leaky Integrate-and-Fire (LIF) model to simulate neuronal responses to different electrical stimuli.

The application lets users select between Burst, Periodic, and Inhibited stimulation patterns.

I uploaded her project files to ChatGPT and asked it to review the code and help me identify something useful to suggest.

We noticed that the web application displays the resulting membrane potential but doesn't show the input current alongside it.

ChatGPT suggested that displaying both the electrical stimulation and the membrane potential would help users understand how different input patterns influence neuronal firing.

I thought this was a useful suggestion because it would make the visualization more informative from a neuroscience perspective.

### 2. Amalia – FACS vs. scRNA-seq Analysis

**Repository:** https://github.com/amaliawb/Assignments

I also reviewed Amalia's application, which compares cell populations measured using FACS and single-cell RNA sequencing.

I asked ChatGPT to suggest a more technical improvement related to testing the application.

ChatGPT suggested adding a test to check how the statistical analysis handles missing values (`NaN`) and populations with very small sample sizes.

For example, it would be useful to verify that missing values are handled correctly and that the program gives an appropriate result or error message when there isn't enough data for a statistical comparison.

I liked this suggestion because missing observations are common in experimental datasets, and testing these cases could make the application more reliable.

## Part 2 – Extending My Differential Equation Visualizer

For the second part of the assignment, I extended my previous differential equation visualizer, which I originally developed using Python and Flask.

My application allows users to enter a differential equation, generate a slope field, and plot a numerical solution using the fourth-order Runge–Kutta (RK4) method.

I asked ChatGPT to suggest an interesting new feature that would build on the existing mathematical calculations.

### New Feature: Multiple Initial Conditions

Previously, the application could plot one numerical solution curve for a single initial condition.

ChatGPT suggested allowing users to enter several initial conditions and visualize their solutions on the same graph.

For example, for the equation:

`dy/dx = x - y`

The user can now enter:

`-2, 0, 2`

The application calculates and plots three solution curves, each starting from a different initial value.

This makes it possible to compare how different initial conditions affect the behavior of solutions to the same differential equation.

I thought this was an interesting addition because it makes the application more useful for exploring differential equations visually.

### How the Feature Was Implemented

ChatGPT helped me modify the existing Flask application and mathematical functions to accept multiple initial values instead of only one.

The updated application:

1. Receives a differential equation and multiple initial conditions from the web form.
2. Parses the equation using SymPy.
3. Generates the slope field using NumPy.
4. Calculates a numerical solution for each initial condition using the existing RK4 method.
5. Plots the solution curves together using Matplotlib.
6. Displays the resulting graph in the Flask web interface.

The original mathematical logic was reused rather than replacing the program with a completely new implementation.

I also added automated tests for the updated functionality using pytest, with ChatGPT's assistance.

## Part 3 – Running the Application

The Day 06 project includes:

- `app.py` – Flask application.
- `slope_logic.py` – Mathematical calculations and numerical solver.
- `templates/index.html` – Web interface.
- `static/style.css` – Website design.
- `test_slope_logic.py` – Automated tests.
- `requirements.txt` – Required Python libraries.

### Installing Dependencies

From the `day06` folder, run:

```bash
python3 -m pip install -r requirements.txt
```

### Starting the Website

Run:

```bash
python3 app.py
```

### Website Address

**http://127.0.0.1:5055/**

This is the local address of my Flask web application.

The website can be accessed through this address while the Flask server is running on my computer. It is not currently a publicly hosted website.

### Running the Tests

To test the mathematical calculations and new feature, run:

```bash
python3 -m pytest test_slope_logic.py -v
```

## Part 4 – Challenges and What I Learned

One challenge I encountered was that port 5055 was already being used by my previous Flask application.

When I tried to start the Day 06 application, I received an error saying that the port was already in use.

ChatGPT helped me identify the Python process occupying the port using:

```bash
lsof -nP -iTCP:5055 -sTCP:LISTEN
```

I then stopped the old process and successfully started the new application on port 5055.

This helped me understand that two applications cannot listen on the same port simultaneously.

I also learned more about reviewing other people's code and giving constructive feedback. Instead of only looking for mistakes, I learned that GitHub Issues can be used to suggest features, improvements, and additional tests.

## AI Assistance

I used ChatGPT throughout this assignment to:

- Review the projects of two other students.
- Understand their code and identify possible improvements.
- Formulate constructive GitHub Issues.
- Suggest a new feature for my differential equation visualizer.
- Write and modify the Python, Flask, HTML, and CSS code for the new feature.
- Add automated tests.
- Troubleshoot the port conflict when running the application.
- Help document the development process in this README.

## Conclusion

This assignment helped me understand how software development involves more than writing code. Reviewing other projects, communicating suggestions, testing functionality, and improving existing applications are also important parts of the process.

Although ChatGPT helped write the code and suggest improvements, working through the assignment helped me become more familiar with GitHub, Flask, pytest, and the process of extending an existing Python project.