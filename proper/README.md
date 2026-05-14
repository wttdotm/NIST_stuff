Let's write out the process

We have a number of resources to work with:
1. The First edition release
    - This has useful stuff like
        - HSF Page templates
        - Ground truth info for the page template characters  (eg. which tempaltes ask the person to write white strings)
        - Assorted / sporadic docuemntation of the tools
        - Theoretically the original 24x24 binary info, but no great way to deal with it immediately

2. The second edition release
    - This one has pretty much only the images, but is generally more useful because of that
    - by_write: split up by writer
    - by_class: split up by type of character
        - Importantly, there is a .mit file which is formatted like so:
            - Line 1: Number N where N is the amount of images of that class
            - Lines 2-N+1: N lines that correlate teh image in this directory with a path to the same file for the original writer, delimited with " ". Eg. "hsf_1_01363.png f0713_17/c0713_17/c0713_17_000126.png"
            - Note that htese are off by 1, 
    - by_field: split up by where in the HSF the character comes from


What we want to achieve:
- Be able to display characters by their relative similarity to each other 
- Be able to create a font out of each person's handwriting
- Be able to 
    


Okay, I hust need to get down this rant before I forget. Basically, the problem starts with the fact that the MNIST dataset is less a dataset and more a collection of directories of somewhat exact copies of hundreds of thousands of files and some oblique, 30 year old maps on how they relate to each other

There are __ different slices of this data:
- by_write: split up by writer
- by_class: split up by type of character (character is defined by ASCII code for the character here, so "4a" for uppercase "J" for example)
- by_field: split up by field of the page it was in (eg. an uppercase field, a field where you write a constitution)
- by_merge: split up by merged classes

Now let's define the task at hand. I want to reconstruct the handwriting of specific writers who contributed to the MNIST dataset.

Of course, that means that we should start by looking at the "by_write" directory. Quickly, however, we run into our first problem.
Here is the path for a random letter from a random writer. What character is this?
`/by_write/hsf_0/f0000_14/u0000_14/u0000_14_00014.png`
From the path, we can tell that it is an uppercase character (u) but "14" gives us nothing to go on. Incidentally, it is a J (we'll be using Js a lot).
You might say, "hey, 14 probably refers to some order, what are the rest of the files named?" And you'd be right, that is the 14th file n the directory, and there is an order... kinda.
Here are teh first 3 files: 
- u0000_14_00000.png
- u0000_14_00001.png
- u0000_14_00002.png
And here are the page they came from. Notice anything?


