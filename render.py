"""Adds an American female voice-over to each video in DATA. Output: out/NUMBER.mp4"""
import pathlib, subprocess, sys
import numpy as np, soundfile as sf
from kokoro_onnx import Kokoro

VOICE = "af_bella"
CTA = "Want the full recipe? It's in the first comment below!"
OUT = pathlib.Path("out"); OUT.mkdir(exist_ok=True)

def run(*a):
    return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True).stdout.strip()

def length(f):
    return float(run("ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f))

def voice(k, lines, wav):
    rate, out = 24000, [np.zeros(int(24000 * 0.15), dtype=np.float32)]
    for line in lines:
        audio, rate = k.create(line, voice=VOICE, speed=1.05, lang="en-us")
        out += [audio.astype(np.float32), np.zeros(int(rate * 0.18), dtype=np.float32)]
    sf.write(wav, np.concatenate(out), rate)

def render(k, item):
    n = item["id"]; src, wav, dst = OUT / f"{n}.src.mp4", OUT / f"{n}.wav", OUT / f"{n}.mp4"
    if not src.exists():
        run("curl", "-fsSL", "--retry", "4", "-A", "Mozilla/5.0", "-o", src, item["url"])
    voice(k, [item["hook"], item["appeal"], CTA], wav)
    total = length(wav) + 0.6
    # The clip repeats if the voice is longer than the video, so the last sentence is never cut.
    run("ffmpeg", "-y", "-loglevel", "error", "-stream_loop", "-1", "-i", src, "-i", wav, "-t", f"{total:.2f}",
        "-map", "0:v:0", "-map", "1:a:0",
        "-vf", "scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,format=yuv420p",
        "-af", "loudnorm=I=-15:TP=-1.5,apad", "-c:v", "libx264", "-preset", "veryfast", "-crf", "21",
        "-c:a", "aac", "-b:a", "160k", "-ar", "44100", "-ac", "2", "-movflags", "+faststart", dst)
    if abs(length(dst) - total) > 0.5:
        raise RuntimeError("wrong length")
    src.unlink(); wav.unlink()

SOURCE = "https://proud-credit.oazrii900.workers.dev/video/{}.mp4"

# number | dish | first sentence | second sentence
DATA = """
227128|Grilled Salmon Salad|Wait until you see how easily this salmon flakes apart!|Smoky, tender, and piled over crisp, fresh greens.
381248|Crispy Skillet Bacon|Hear that sizzle? That's bacon done right!|Crispy edges, smoky flavor, and perfect color on every strip.
227132|Braised Pork Belly|One bite of this and dinner is officially ruined for everything else!|Tender, glossy pork in a rich, savory sauce.
167592|Raspberry Mousse Cake|This might be the prettiest slice of cake you'll see all week!|Silky pink mousse, soft layers, and bright raspberry in every forkful.
202244|Fluffy Buttermilk Pancakes|Stop scrolling, because this pancake stack is unreal!|Soft, golden, and stacked sky high with syrup.
353574|Hot Fudge Sundae|Look at that fudge run all the way down!|Creamy vanilla ice cream under warm, glossy chocolate.
363895|Berries and Cream|Berries plus cream, and it's absolutely gorgeous!|Juicy blackberries and raspberries diving into silky cream.
395846|Chocolate Truffles|If chocolate is your love language, come closer!|Smooth, glossy, and melt-in-your-mouth rich.
197327|Double Decker Cheeseburger|Skip the drive-through and make this one at home!|Two juicy patties, melty cheese, and crisp lettuce.
381237|Bacon Cheeseburger|Okay, this burger is not playing around!|Juicy beef, gooey cheddar, and smoky bacon on a toasted bun.
318798|Crispy French Fries|These fries stay crispy to the very last bite!|Golden outside, fluffy inside, and seriously hard to share.
381239|Toasted Brioche Burger Buns|The secret to a great burger starts right here!|Buttery, golden buns, toasted until perfectly crisp.
381240|Smash Burger Patties|Watch that cheese melt, because it gets me every time!|A juicy, seared patty under a blanket of cheddar.
381241|BBQ Bacon Double Burger|You're going to need two hands and a napkin for this!|Smoky barbecue sauce, crispy bacon, and melted cheese.
383258|Chicken Salad Sandwich|Lunch just got a whole lot better!|Creamy filling and fresh greens on a hearty, seeded roll.
227127|Homemade Flatbread Pizza|Pizza night is about to look very different!|A crisp golden crust, bubbly cheese, and a drizzle of olive oil.
335643|Crispy Chicken Spaghetti|This is the pasta dinner everybody asks for twice!|Crispy golden chicken over saucy, twirly spaghetti.
364906|Pan-Seared Filet Mignon|Steakhouse at home, and it's easier than you think!|A deep golden crust with a tender, juicy center.
368787|Grilled Ribeye with Asparagus|Look at that perfect pink center!|Juicy, smoky ribeye with tender asparagus on the side.
368786|Grilled New York Strip Steak|This is how you win steak night!|Bold grill marks, juicy slices, and roasted garlic on the side.
368788|Garlic Herb Grilled Steak|One slice, and you'll cancel that dinner reservation!|Charred outside, tender inside, and full of flavor.
364687|Spaghetti Carbonara|That fork twirl is everything!|Silky, creamy pasta loaded with crispy, savory bacon.
359755|Creamy Chicken Mushroom Pasta|Cozy dinner, one big bowl, and zero leftovers!|Tender chicken and mushrooms in a light, creamy sauce.
359761|Chicken Pasta with Cherry Tomatoes|This bowl tastes like a weeknight vacation!|Golden chicken, juicy tomatoes, and fresh herbs over pasta.
364047|Spaghetti Bolognese|Nothing beats a steaming bowl of this!|Rich, meaty sauce hugging every strand of spaghetti.
198989|Rainbow Fruit Salad|Your breakfast table needs this much color!|Sweet berries, juicy citrus, and pure sunshine in a bowl.
198867|Golden Pancake Stack|Saturday morning called, and it wants these pancakes!|Fluffy, golden, and stacked just right.
286189|Creamy Banana Porridge|The coziest five minutes of your whole morning!|Warm, creamy, and topped with sweet banana slices.
364873|Chocolate Chip Muffins|These bakery-style muffins never last an hour!|Tall golden tops, soft crumb, and plenty of chocolate.
129577|Egg and Potato Salad|The potluck bowl that always comes home empty!|Creamy, colorful, and loaded with tender eggs.
343946|Rustic Country Bread|Can you smell this fresh loaf from there?|A crackly golden crust with a soft, airy center.
363897|Rosemary Focaccia|If you can stir, you can make this bread!|Golden, dimpled, and glistening with olive oil and herbs.
363892|Lemon Meringue Pie|Wait for that toasted top!|Tangy lemon filling under fluffy, golden meringue.
381130|Honey Toast|The simplest treat with the biggest payoff!|Warm, crusty bread soaking up golden honey.
371575|Homemade Vanilla Ice Cream|You can make this without a fancy machine!|Creamy, dreamy vanilla in a crisp waffle cone.
363988|Jammy Soft-Boiled Eggs|This is what the perfect egg looks like!|Tender whites with a rich, golden, jammy center.
367301|Lemon Thyme Butter Cake|This golden square is pure comfort!|Soft, buttery, and finished with fresh thyme.
129579|Slow Roasted Lamb Shank|Fall-off-the-bone tender, and I mean it!|Rich, slow-roasted meat with sweet cherry tomatoes.
323759|Lattice Berry Pie|Grandma would be proud of this lattice!|Flaky golden crust and juicy berries bubbling through.
219083|Veggie Rice Bowl|Dinner in a bowl, ready before you know it!|Fluffy rice topped with saucy, colorful veggies.
367849|Creamy Herb Yogurt Dip|Put this on the table and watch it disappear!|Cool, creamy, and swirled with olive oil and fresh herbs.
293519|Sparkling Fruit Punch|The most refreshing thing you'll see today!|Berries, kiwi, and citrus dancing in icy bubbles.
290666|Seasoned Garlic Fries|Just one fry? Good luck with that!|Hot, crispy, and tossed in garlicky seasoning.
202246|Vanilla Pudding with Blueberries|Old-fashioned pudding, and it's still the best!|Silky vanilla cream with fresh, sweet blueberries.
220921|Homemade Vanilla Latte|Save your coffee shop money and make this instead!|Smooth espresso under velvety steamed milk.
301688|Strawberry Boba Tea|This pink drink is as good as it looks!|Icy strawberry, creamy milk, and chewy boba pearls.
256918|Iced Coffee Float|Coffee and dessert in one tall glass!|Bold coffee topped with a creamy, frothy cloud.
343945|Classic Cherry Pie|A pie cooling by the window, just like the good old days!|Buttery, flaky crust and sweet cherry filling.
381238|Thick Cut Bacon|Breakfast just got serious!|Thick, smoky bacon, sizzling until perfectly crisp.
389568|Iced Holiday Fruitcake|I promise, this is a fruitcake people actually want!|Moist, spiced, and covered in snowy white icing.
389570|Warm Apple Crumble|This is what a cozy evening tastes like!|Bubbling apples under a buttery, crunchy topping.
389564|Sticky Toffee Pudding|Watch that toffee sauce go!|Warm, tender cake soaked in buttery caramel.
389571|Cherry Lattice Pie|This pie belongs in the middle of your holiday table!|Juicy cherries under a golden, flaky lattice.
389576|Chocolate Yule Log|It looks fancy, but you can absolutely do this!|Soft chocolate sponge rolled up with silky cream.
389575|Custard Tarts|Fresh out of the oven, and already disappearing!|Crisp, flaky shells filled with golden, creamy custard.
389562|Double Chocolate Brownies|Oh my goodness, look at that chocolate!|Fudgy, chewy brownies under a river of warm chocolate.
389572|Jam Thumbprint Cookies|The cookie that wins every single cookie swap!|Buttery, tender, and filled with sweet red jam.
389560|Chocolate Dipped Strawberries|Two ingredients, and everyone thinks you're a genius!|Juicy strawberries dipped in smooth, glossy chocolate.
389567|Holiday Mince Pies|Your whole house is going to smell amazing!|Golden little pies with a warm, spiced fruit filling.
389558|Loaded Hot Chocolate|This mug is basically a hug!|Rich cocoa piled high with whipped cream and marshmallows.
387363|Spiced Hot Cocoa|Snowy nights were made for this!|Warm, chocolatey, and finished with a swirl of cream.
248262|Decorated Gingerbread Cookies|Make these once, and it becomes a tradition!|Spicy, crisp gingerbread with sweet white icing.
387354|Cinnamon Spice Cookies|Cookies, candles, and a quiet kitchen. Perfect!|Soft, warmly spiced, and just sweet enough.
389565|Gingerbread Men|Guess what just came out of the oven!|Crisp edges, warm spices, and the cutest little smiles.
389573|Buttery Shortbread|Three simple ingredients, and pure magic!|Crumbly, golden, and unbelievably buttery.
353572|Warm Berry Cobbler with Ice Cream|Warm cobbler, cold ice cream. Need I say more?|Bubbling berries, melting vanilla, and a honey drizzle.
389584|Herb Roasted Turkey|This is the turkey everyone will talk about!|Golden, crispy skin with juicy, tender meat.
389585|Classic Roast Turkey|Nervous about the turkey? Don't be!|Beautifully golden outside and juicy all the way through.
389578|Garlic Butter Roasted Turkey|Here comes the best part, the garlic butter!|Crispy golden skin, basted until it shines.
389583|Roasted Turkey Breast|No whole bird? No problem at all!|Juicy, herb-crusted slices that carve like a dream.
389581|Stuffed Turkey Roll|Wait until you see the inside of this!|Tender turkey wrapped around a savory herb stuffing.
389582|Oven Roasted Chicken|Sunday dinner, but make it unforgettable!|Crispy, golden skin and roasted veggies all around.
"""

if __name__ == "__main__":
    k = Kokoro("k.onnx", "v.bin"); bad = []
    for line in DATA.strip().splitlines():
        number, dish, hook, appeal = line.split("|")
        item = {"id": number, "url": SOURCE.format(number), "hook": hook, "appeal": appeal}
        try:
            render(k, item); print("ok", item["id"], flush=True)
        except Exception as e:
            bad.append(item["id"]); print("FAILED", item["id"], getattr(e, "stderr", "") or e, flush=True)
    print("failed:", bad)
    sys.exit(1 if len(bad) > 5 else 0)
