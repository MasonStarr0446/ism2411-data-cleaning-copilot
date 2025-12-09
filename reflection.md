

1.In this project i used copilot to generate the intial structure and logic for most functions in the file, but most notably load_data, clean_column_names, handle_missing_values, and remove_invalid_rows. To prompt copilot i asked for clear comments above each function explaining what the function should do and why it was needed. After going over the function using the same thought process as copiolot for insporation, i used copilot for implementaion.

2.
I tried not to use copilots suggestions as verbatim. i made some changes to better fit the dataset such as clean_column_names basic string replacement approach compared to regular expressions.


3.
This assignment reinforced how important basic data cleaning steps are befote any real analytics can take place. everything regarding cleaning requires deliberate deciions.for example, choosing to fill missing quantities with zero preserves rows while still indicating that no units were sold, whereas dropping all missing rows would reduce the dataset.
