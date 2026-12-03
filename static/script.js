
const challenges = [

    "Recreate an embarrassing old photo and post the result in our group chat.",

    "Sing 15 seconds of your favourite karaoke song with maximum confidence.",

    "Draw all four of us in two minutes. No erasing allowed.",

    "Make a terrible Christmas snack and give us an honest food review.",

    "Dress like another person from our group and let us guess who.",

    "Deliver a dramatic holiday speech like you just won an Oscar.",

    "Create a fake perfume advertisement using something from your kitchen.",

    "Make a Bollywood movie trailer about our friend group.",

    "Give everyone in our group a ridiculous Dundie Award.",

    "Make a presentation explaining why you deserve to be Santa.",

    "Record a dramatic Christmas dance for 20 seconds.",

    "Make a breaking news report about our friend group.",

    "Describe each person in the group using only three emojis.",

    "Create a Christmas outfit using random things from your wardrobe.",

    "Make a dramatic apology video for being the worst Secret Santa.",

    "Imitate everyone in the friend group in a single video.",

    "Create a fake luxury advertisement for a completely useless object.",

    "Give us a Christmas room tour like a lifestyle influencer.",

    "Make an album cover featuring yourself as a Christmas pop star."

];


function generateChallenge() {

    const field = document.getElementById("challenge");

    if (!field) return;

    const options = challenges.filter(
        item => item !== field.value
    );

    const randomIndex = Math.floor(
        Math.random() * options.length
    );

    field.value = options[randomIndex];

}


// Christmas countdown

const deadline = new Date(
    "2026-12-25T00:00:00-05:00"
).getTime();


function updateCountdown() {

    const element = document.getElementById("countdown");

    if (!element) return;

    const remaining = deadline - Date.now();

    if (remaining <= 0) {

        element.textContent = "Merry Christmas! 🎄";

        return;

    }

    const days = Math.floor(
        remaining / 86400000
    );

    const hours = Math.floor(
        (remaining % 86400000) / 3600000
    );

    const minutes = Math.floor(
        (remaining % 3600000) / 60000
    );

    const seconds = Math.floor(
        (remaining % 60000) / 1000
    );

    element.textContent =
        `${days}d : ${hours}h : ${minutes}m : ${seconds}s`;

}

updateCountdown();

setInterval(updateCountdown, 1000);


// Falling snow

const snow = document.getElementById("snow");

if (snow) {

    for (let i = 0; i < 35; i++) {

        const flake = document.createElement("span");

        flake.className = "snowflake";

        flake.textContent = "❄";

        flake.style.left =
            Math.random() * 100 + "%";

        flake.style.fontSize =
            8 + Math.random() * 15 + "px";

        flake.style.opacity =
            Math.random() * 0.7;

        flake.style.animationDuration =
            5 + Math.random() * 10 + "s";

        flake.style.animationDelay =
            -Math.random() * 10 + "s";

        snow.appendChild(flake);

    }

}
