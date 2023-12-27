# FireZoneRecognition
## Task
According to the custom-built datastructure, you need to group rooms with different functions into different **Fire Zones**.

## Disclaimer
You need to check the file path.

## Data I need to use
First, you need to know the property of walls, some walls are Fiewalls, but others are not.<BR>
The key command line 1) `bb.child('Spaces').children.values()`, FOR LOOP<br>
The key command line 2) `bb.child('Surfaces').children.values()`, FOR LOOP<br>
The key command line 3) `each.__dict__()`, which checks all information about one space or one surface<br>
The key command line 4) `each.isFireWall == True`, FIREWALL OR NOT<br>
The key command line 5) `each.adjacentSpace`, you can check interior wall or exterior wall. this command is exclusive to surface<br>
The key command line 6) `each.func`, is exclusive to every space, you can know whether this space has function or not<br>

## workflow
That is not diffiuclt like I expected before. 
1. You need to create a dict or something like that. Taking a dictionary as an example, the key is every space ID. you need to notice that this space MUST HAVE A FUNCTION. and every value is a list containing **spaces IDs** next to this key ID.
2. But there are something you need to notice. If the interior wall is **FIREWALL**, we DONT think these two rooms are not adjacent!!!! THAT REALLY MATTERS. In addition, if the adjacent room dont have any function, it is not allowed to be added in the corresponding value.
3. Once you get the dictionary, the next step is related to [Community-Detection Algorithm](https://towardsdatascience.com/community-detection-algorithms-9bd8951e7dae), but it is much simpler than this concept.
4. In terms of the step 3, you can utilize the third-party python package [networkX](https://networkx.org/), you can achieve this goal follwoing the [turtorial](https://networkx.org/documentation/stable/tutorial.html#analyzing-graphs), the specific part is **Analyzing graphs**
