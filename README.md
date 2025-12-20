
# smart-process-industry-message-debugger

![ALCHIMIA project logo](docs/figures/alchimia.png)


## Introduction

This system enables the monitoring of Smart Data Model messages from a message broker (Kafka in this case), saving the related metadata into a database for later browsing.
The data should come in _heats_, that is, it is assumed that industrial batch processes are being observed.
The expected metadata fields follow the new Smart Data Model subject, "IndustrialProcess", developed in the Horizon-Europe-funded project ALCHIMIA:
[https://github.com/smart-data-models/dataModel.IndustrialProcess](https://github.com/smart-data-models/dataModel.IndustrialProcess)

![Browser UI screenshot](docs/figures/screenshot_browser_gui.png)

In real use cases, each heat usually follows a particular message sequence.
Although this tool is agnostic of this sequence, it provides you with an overview of the messages received for each heat.

The supported metadata fields are:

- From generic Smart Data Models JSON:
  - `dateCreated` and `dateModified` (in the future, maybe `dateObserved` too)
  - `id`
  - `type`
- From the "IndustrialProcess" JSON data model of ALCHIMIA project:
  - `processName`
  - `heatNumber`
- Other metadata:
  - message reception time

The components are:

- [Listener](listener) to collect message metadata; deploy one per topic, assuming there is one topic per process
- [Browser](browser) to view the messages; one instance can show data from multiple database tables

![Illustration of listeners and browser](docs/figures/sdm-debugger.drawio.png)


## Run it for development/experimenting

Requirements:

- Docker installed (assuming Windows with Docker Desktop)
- Python (preferably version 3.11, but maybe this is not important)
- Port 80 free (or configure another port for Browser)
- Kafka ports free; see [compose.yml](compose.yml)

Steps (Windows!):

1. Build and start the system:

    - If updating SDM Message Debugger, change the version ID in [docker.env](docker.env)
    - Build with [compose_build.bat](compose_build.bat)
    - Run with [compose_up.bat](compose_up.bat)

2. Because Listener most likely just failed due to the database still starting, restart it manually from Docker UI if needed (too busy to add any `wait-for-it` script for now)

3. To generate some messages for the Listener to grab:

    - Navigate to [dev_datasource](dev_datasource)
    - Create a virtual Python environment and activate it
    - Install the dependencies from `requirements.txt`
    - Run `python app.py`

4. To view the stored messages, use Browser at [http://localhost/sdm-debugger](http://localhost/sdm-debugger)


## Login system for Browser app

### Default: no real login

By default, there is no actual login required.


### External login page with Flask

To require login (e.g., with LDAP), you must use an external login service with Flask.
This is configured with the environment variables, after which the login screen will redirect you to the external login page (wherever this is located).
The external GUI must share the same environment configuration for:

- secret key,
- login domain name,
- and Flask version.

It is assumed that the external login page will redirect the user back to the Browser webapp, and this redirect address is defined with URL query parameters.
This functionality was designed especially to operate with BFI's EAF webapp.


## Before you deploy!

Make sure to assign an explicit consumer group ID to _all_ your Kafka clients reading from the same topic as Listener.

It seems that otherwise Kafka will think the Listener is a good load balancer for your actual Kafka data consumers, which is not what you want.
Instead, you want to see the same messages in this system as your actual data consumers see.


## Acknowledgment

![European flag](docs/figures/eu_150px.png)

This work has been supported by the project "Data and decentralized Artificial intelligence for a competitive and green European metallurgy industry" (ALCHIMIA), which has received funding from the European Union's Horizon Europe research and innovation programme under grant agreement No. 101070046. Views and opinions expressed are, however, those of the authors only and do not necessarily reflect those of the European Union. Neither the European Union nor the granting authority can be held responsible for them.


## More information

- [https://alchimia-project.eu](https://alchimia-project.eu)
- [https://github.com/alchimia-project](https://github.com/alchimia-project)
- [https://github.com/smart-data-models/dataModel.IndustrialProcess](https://github.com/smart-data-models/dataModel.IndustrialProcess)
