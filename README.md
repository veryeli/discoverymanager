# Discovery Manager

Downloads discovery links from axon and more, uploads them to box and more.


## Structure

### extract-links module

gets all potential emails containing discovery from a gmail inbox. Uploads any that seem to contain discovery to a database

### process-email module

accesses the database to retrieve emails containing discovery links. Processes these emails to extract the links and uploads them to box. Updates email status

### characterize-discovery module

custom code to figure out where in box the new discovery emails should go

### process-files module

unzips zipfiles and characterizes the contents of files

### test module

contains unit tests for all modules