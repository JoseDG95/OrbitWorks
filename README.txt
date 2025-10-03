This Client-Server application is conformed by 2 different scripts made to be executed in the same computer:

- Server.py -> Server of the system, listend to the direction (localhost) and when a TC arrives, decomute it and send TC to the units (virtually); is TC is in wrong format it returns an error. 
Then recover TM values, build the frame and return it to the client.

-Client.py -> It offers a simple interface for letting the user send ON/OFF command automatically, or build the hole frame by itself. 
Then, when TM arrives from server, decomute it and shows the results by console log; and register it in a log file (txt).