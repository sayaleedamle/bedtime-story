"""Ready-made story ideas for the picker, by age band. Edit freely.

Category keys must match the story categories, and band keys the age bands.
"""

# category -> (tab label, line under the tabs)
THEMES = {
    "bedtime_adventure": (":material/explore: Adventures", "Gentle journeys that end safe and sound at home."),
    "animal_friend": (":material/pets: Friends", "Kind animals who learn to trust each other."),
    "everyday_life_lesson": (":material/home: Everyday", "Little moments that feel big at the time."),
    "silly_funny": (":material/mood: Silly", "Mix-ups and giggles before lights out."),
}

# age band -> category -> [(icon, card title, story idea), ...]
IDEAS = {
    # Ages 5 and 6: familiar things and one simple, cosy problem.
    "5-6": {
        "bedtime_adventure": [
            ("🐭", "The Moon Pebble", "A little mouse who finds a shiny pebble in the garden"),
            ("🧸", "Teddy's Night Walk", "A teddy bear who goes looking for a missing blanket"),
            ("⭐", "The Little Star", "A baby star who wants to say goodnight to everyone"),
            ("🚂", "The Sleepy Train", "A toy train that takes the animals home to bed"),
        ],
        "animal_friend": [
            ("🐶", "Puppy and Duckling", "A puppy who helps a lost duckling"),
            ("🐰", "Two Bunnies", "A bunny who shares a carrot with a new friend"),
            ("🐘", "Big and Small", "A baby elephant who becomes friends with an ant"),
            ("🐸", "Hop With Me", "A frog who wants someone to jump in puddles with"),
        ],
        "everyday_life_lesson": [
            ("🪥", "Brush, Brush", "A little girl who does not want to brush her teeth"),
            ("🧩", "Taking Turns", "Two children who both want the red crayon"),
            ("🧺", "Toys Away", "A boy who learns where all his toys sleep"),
            ("👟", "My Own Shoes", "A child who tries to put on shoes all by themselves"),
        ],
        "silly_funny": [
            ("🐮", "The Cow Who Quacked", "A cow who wakes up saying quack"),
            ("🎩", "Too Many Hats", "A cat who wears every hat in the house"),
            ("🥞", "The Runaway Pancake", "A pancake that does not want to be flipped"),
            ("🛁", "Bubble Trouble", "A bath with bubbles that will not stop growing"),
        ],
    },
    # Ages 7 and 8: a small quest or feeling, with one twist.
    "7-8": {
        "bedtime_adventure": [
            ("🐭", "The Moonbeam Trail", "A mouse who follows a moonbeam into the garden"),
            ("⛵", "The Paper Boat", "A paper boat that sails across a puddle at night"),
            ("🚀", "The Sleepy Planet", "A little astronaut who visits a sleepy planet"),
            ("🐻", "The Perfect Pillow", "A bear cub looking for the perfect pillow"),
        ],
        "animal_friend": [
            ("🐢", "Pond Pals", "A shy turtle who makes a friend at the pond"),
            ("🦊", "The Shared Garden", "A fox and a hen who plant a garden together"),
            ("🐿️", "The Missing Acorns", "A squirrel who wrongly blames a neighbour for lost acorns"),
            ("🦉", "The Singing Lesson", "An owl who teaches a bat to sing"),
        ],
        "everyday_life_lesson": [
            ("🎒", "The New School", "A child's first day at a new school"),
            ("🌳", "One Swing, Two Sisters", "Two sisters who both want the same swing"),
            ("🖍️", "The Borrowed Markers", "A girl who breaks her brother's marker and must decide what to say"),
            ("🚲", "Two Wheels", "A boy who learns to ride a bicycle"),
        ],
        "silly_funny": [
            ("🐕", "Mayor for a Day", "A dog who becomes mayor for a day"),
            ("🍌", "Banana Mix-Up", "A family that orders far too many bananas by mistake"),
            ("🦒", "Hide and Peek", "A giraffe who tries to hide during hide-and-seek"),
            ("🧦", "Socks on Holiday", "Socks that go on holiday without telling anyone"),
        ],
    },
    # Ages 9 and 10: mysteries, teamwork and harder choices.
    "9-10": {
        "bedtime_adventure": [
            ("🗺️", "The Attic Map", "Two cousins who follow an old map found in the attic"),
            ("🏮", "The Lighthouse Signal", "A girl who works out what a blinking lighthouse is trying to say"),
            ("🌌", "Station Nine", "A young inventor who fixes a space station before bedtime"),
            ("📚", "After Closing", "A boy who discovers the library changes at night"),
        ],
        "animal_friend": [
            ("🐋", "The Whale's Song", "A whale with an unusual song who searches for someone who understands it"),
            ("🐺", "The Newcomer", "A young wolf who is the new member of a pack of dogs"),
            ("🐙", "Eight Hands", "An octopus and a crab who rebuild a reef together"),
            ("🦅", "Learning to Trust", "A hawk with a sore wing who accepts help from a sparrow"),
        ],
        "everyday_life_lesson": [
            ("🏆", "The Team Captain", "A new team captain who must choose between winning and including a friend"),
            ("🎹", "The Recital", "A boy who wants to quit piano the week before the recital"),
            ("💬", "The Rumour", "A girl who hears a rumour about her best friend"),
            ("🔬", "The Science Fair", "A student whose science project fails the night before the fair"),
        ],
        "silly_funny": [
            ("🤖", "Helpful Robot", "A homework robot that takes every instruction far too literally"),
            ("🎂", "The Great Bake-Off", "A grandfather who enters a baking contest without knowing how to bake"),
            ("🦜", "The Parrot Reporter", "A parrot who repeats family secrets at the worst moments"),
            ("🕰️", "Backwards Day", "A town where all the clocks start running backwards"),
        ],
    },
}
