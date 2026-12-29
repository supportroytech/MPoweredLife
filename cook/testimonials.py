"""Unique testimonials and reviews for the site.

Quotes come from the WeTransfer Word files. Names and places that appear
only on the existing site slides are kept. The same quote is stored once.
"""
import html

from testimonials_sr import SR

GROUPS = [
    ("retreats", "Detox Retreats", "Detoks retreat programi"),
    ("body", "Total Body Cleanse", "Čišćenje celog tela"),
    ("scalp", "Scalp and Hair Detox", "Detoks kože glave i kose"),
    ("harmonyum", "Harmonyum", "Harmonyum"),
]

# featured on the homepage, in this order
FEATURED = ["lovro", "lidija", "milena", "roza", "cila", "aleksandra"]

REVIEWS = [
    {
        "id": "lovro",
        "group": "retreats",
        "name": "Lovro, Croatia",
        "paras": [
            "The detox retreat in Ohrid gave me an unforgettable experience, wonderful people, energy, and environment. We were truly treated to the very best. Milica showed us by example how this kind of lifestyle can be lived—and that it’s truly possible.",
            "Even though surviving five days on just fruits and vegetables—three of which were only juices—seemed impossible at first, with Milica, her mother, and the other participants, everything felt easy and joyful.",
            "Since I hadn’t heard of any similar programs nearby, it wasn’t difficult to put my health first and make the journey from Zagreb to Ohrid. But this wasn’t just about cleansing the body—it was also about spiritual growth, emotional release, and a deep encounter with myself.",
            "After this experience, you’ll love yourself, life, people, and whole plant-based foods even more—so much so that you won’t want to go a single day without them!",
            "Going to Ohrid may have been, if not the best, then certainly one of the best decisions I made in 2023.",
        ],
    },
    {
        "id": "milanka",
        "group": "retreats",
        "name": "Milanka, Serbia",
        "paras": [
            "This detox in Barcelona helped me enormously in every aspect—especially the amazing massages. Karim has golden hands, and the combination of cleansing was phenomenal.",
            "I met wonderful people for the first time, and we had such a great time together. We supported each other like old friends, even though it was our first meeting. Thank you all for your support: Žika, Vinka, Boba, Sigi, Ljubinka, Ljilja—and my unforgettable roommate Cila. And you, Milica—just keep going. Greetings to everyone.",
        ],
    },
    {
        "id": "ljuba-group",
        "group": "retreats",
        "name": "Ljuba, Ljilja and Simona, Denmark",
        "paras": [
            "Before the trip we were a bit skeptical—could we really handle such sudden changes? Drinking so many juices with all the tinctures felt like a leap of faith... honestly.",
            "But we didn’t regret it for a second. We didn’t feel hunger at all… Our energy was at a solid, enviable level. The morning routines—gentle yoga breathwork—were fine, though we did miss having slightly more intense workouts after breakfast or lunch.",
            "We were a bit anxious and unsure how things would go with new, unfamiliar people... but somehow we fit in quickly. Every day brought magical and unforgettable moments—walking barefoot on grass, strolls to the sea, trips to the market for shopping. We exchanged experiences, learned together about health, nutrition, supplements, vitamins, and minerals. There were also moments for laughter, pranks, dancing, and music—and before we knew it, it was over.",
            "What was truly the best part? Five days without worrying about buying or preparing food, because our detox juices were waiting for us in the fridge.",
            "All in all, our bodies feel lighter—both physically and mentally—and we leave with the experience and understanding that we need to nourish ourselves with good things. Our cells thrive on healthy food—vegetables and greens that are easy to digest.",
            "Plus, quitting coffee after the detox was a big win for one of us who was a coffee addict…",
        ],
    },
    {
        "id": "cila",
        "group": "retreats",
        "name": "Čila, Serbia",
        "paras": [
            "The experience was wonderful. It meant so much to me. We were incredible together and supported each other when things got toughest. The energy we shared was indescribable—thank you all for sharing it with me. I love you all and sending love up to the sky.",
        ],
    },
    {
        "id": "vinka-a",
        "group": "retreats",
        "name": "Vinka, Austria",
        "paras": [
            "Honestly, it was the best vacation I’ve ever had—I’ve never rested better than there, with you all. For me, it was a true rebirth.",
            "Especially on Tuesday—the Day of Silence—that was the highlight. That’s when I reset and truly revived. I must say, I found spending time with myself incredibly fun, interesting, and entertaining—never once boring! Nothing felt hard or difficult.",
            "I want to thank you all from the bottom of my heart, especially “daughter” Milica and her amazing team. A special greeting and gratitude go to my brother Karim. Sending warm wishes to everyone and eagerly looking forward to our next meeting.",
            "I also want to give heartfelt thanks to my husband and life partner for choosing this retreat—I'm so proud of him (though I can't say that too often, or else he might get a big head).",
            "I love you all, sincerely sending warm greetings and thank you for everything.",
        ],
    },
    {
        "id": "vinka-b",
        "group": "retreats",
        "name": "Vinka, Austria",
        "paras": [
            "The detox in Barcelona was beautiful, wonderful, and unforgettable. The group felt hand-picked—we all connected so naturally, as if we’d been one family all along. It was truly unbelievable. I want to thank each and every one of you for your kindness and amazing support.",
            "We learned so many new things, exchanged knowledge, recipes, and ideas about health, nutrition, and life itself. Thank you all for that.",
            "As for the detox itself—I absolutely loved it and enjoyed every second. It wasn’t difficult for me at all; in fact, I felt completely renewed and truly enjoyed every moment.",
            "I had Harmonyum therapy and a hair detox with Milica—both were indescribable and phenomenal. I wholeheartedly recommend them to everyone—they truly work. And the massages from \"brother\" Karim brought me back to life. His hands are magical—pure gold. Huge respect and gratitude to him for everything.",
            "A big thank-you and praise to “Mama” and “Auntie” who guided us through the entire detox and prepared us delicious salads and fruit and vegetable juices. And special thanks for the stuffed peppers—they were the absolute best!",
            "Thank you all from the bottom of my heart. Keep doing what you’re doing, stay just the way you are. Sending kisses and warm greetings to everyone.",
            "As for the workouts—personally, I think more could be added, but of course that depends on the group and their specific health conditions, so it needs to be adapted accordingly.",
            "Oh—and one more thing I forgot to mention: after the last detox in Pula, I stopped drinking coffee and started doing daily hot/cold showers and dry brushing before bathing.",
        ],
    },
    {
        "id": "ziko-song",
        "group": "retreats",
        "name": "Žiko, Austria",
        "paras": [
            "We sailed on a detox boat, with our captain at the helm. The crew was professional and exceptionally kind, performing their duties with great dedication and love.",
            "During the journey, we went through various programs, including exercise, education on health and nutrition, as well as a deeper exploration of ourselves and our inner being. We sailed through calm seas, but also through turbulent storms; waves splashed over us, and winds tossed us from side to side. Still, our captain guided us safely and securely to our destination.",
            "I would like to take this opportunity to express my gratitude to Captain Milica and her crew – Jasmina, Smilja, and Karim – as well as to the guests aboard: Dragana, Bojana, Zora, and Vinka.",
            "I will share more about this unforgettable journey in my next message. Sending a warm hug to all of you.",
        ],
    },
    {
        "id": "ziko-letter",
        "group": "retreats",
        "name": "Žiko, Austria",
        "paras": [
            "Dear Milica, after completing the five-day intestinal detox with a wonderful team alongside you, I feel utterly reborn. This program wasn’t just a physical challenge—it was a chance for profound spiritual and mental renewal. It was far more than a typical detox—it was an approach to health that reminded me how vital it is to care for every part of myself.",
            "Each day was filled with thoughtfully designed activities that nourished both body and soul. We began with morning yoga and breathing exercises to awaken energy and set a solid foundation for the day. The breath work sessions helped me focus and find calm, while the tinctures we used provided much-needed support throughout the cleansing process.",
            "I’d particularly highlight the massage (with my friend Karim) and the sense of harmony it created, as well as the alternating cold and hot showers, which further stimulated my body and enhanced detoxification. Additionally, the black stomach mask had an incredibly soothing effect, and the facial and eye exercises contributed to a refreshed appearance and a sense of relaxation.",
            "One of the most profound moments in this program was the day of silence—without phone, writing, or reading (and I managed it!). It was an opportunity for introspection, inner connection, and fully embracing the present. That day brought peace, harmony, and a deep release from everyday stress.",
            "Daily social moments were unforgettable too—walking barefoot on grass and stone, exchanging experiences with fellow participants, joint health education sessions, and watching thought-provoking films together. We visited beautiful places like Pula and Medulin, and each time we ventured into nature, I felt a powerful sense of connection to the surroundings. Harvesting figs with Bojana was especially delightful.",
            "This detox taught me so much about myself, my body, the value of silence, and the importance of gentle self-care. Through all these activities, and with your generous support, Milica, I feel I achieved something truly remarkable. Words alone can’t describe this experience—it must be lived.",
            "I want to thank you, Milica, for your patience, strength, understanding, and superb organization—and especially my wife Vinka, who supported me on this journey and in all paths thus far.",
        ],
    },
    {
        "id": "ziko-spain",
        "group": "retreats",
        "name": "Žiko, Austria",
        "paras": [
            "I won't write too much about the detox — I’ve completed the 15-day detox twice, as well as the group colon detox twice before. I’ve shared these experiences previously and I’m happy to talk more in detail with anyone interested.",
            "I’ll just note that I began detoxing for health reasons—to do something good for my body. I’m aware of how much food and drink we consume daily, and I believe detox is the least we can gift ourselves. In life we clean everything—homes, cars, phones—but we often forget to cleanse our body and mind.",
            "Spiritual cleansing is a separate topic. I believe everyone should approach that according to their own beliefs, faith, and experience—and in the way that suits them best. I think dedicating time to that is important.",
            "This time, I want to especially thank my Vinka, who joined me for detox last year—out of love and support. This year, we journeyed through detox together in Spain, experiencing life in a country whose language we don’t speak—and I am proud we made it all the way. Without you, Vinka, this journey wouldn’t have been possible. Thank you from the heart, and thank you for the therapies you shared with me.",
            "I also want to thank Milica and her team for their outstanding organization—this wouldn’t have been the same without you. Your dedication and support meant a great deal to us.",
            "In Spain I met wonderful souls who left a mark on me. We will stay in touch, and if God wills—perhaps our paths will cross again.",
            "These experiences have once again shown me how vital it is to care for ourselves—physically, mentally, and spiritually. Detox is not just cleansing the body, it’s an opportunity for a reset, deeper self-understanding, gratitude, and connection with people.",
            "I’m thankful to God for everything I’ve been through—for every challenge and every victory. I’m thankful to the people who supported me—or who consciously or unconsciously taught me something new.",
            "May health, peace, and love guide us all—from the inside out. Thank you all for the beautiful time together and mutual support. If I’ve ever offended anyone—consciously or unconsciously—I sincerely apologize. Please forgive me. Thank you again, from the heart.",
        ],
    },
    {
        "id": "sahzija",
        "group": "retreats",
        "name": "Šahzija, Croatia",
        "paras": [
            "Dear Milica, I want to express my personal and heartfelt gratitude for the experience, the benefits, and the valuable lessons I gained during your Detox Retreat Program in Istria in 2023.",
            "We grow together, we learn together—but it’s the kind of soul-deep connections with others that I cherish most. Honestly, if God hadn’t opened my eyes, I never would have loved the whole world. There are countless gifts I received—but a few things really stood out: I became aware of certain truths, absorbed meaningful messages, cleansed my intestines—which in fact was the first step, the initial push for what’s to come.",
            "I’m glad you do what you do, or rather—glad that you are who you are. It was perfect. First class. Everything. Your team is wonderful, and together we created an energy that I simply don’t want to leave.",
            "I’m continuing on this path, and I believe that soon I will feel representative—you can count on me in your winning team. Big love to you. For now that’s it. God bless you all.",
        ],
    },
    {
        "id": "bojana-retreat",
        "group": "retreats",
        "name": "Bojana, Austria",
        "paras": [
            "I am very pleased that I learned so much about health, because that was the main reason I came—to learn how to address the health issues I have, and I feel that I’m on a good and completely natural path toward that.",
            "Even more dear to me is that I gained new lifelong friends and shared unforgettable moments with each of you—thank you for that. I wish all of you lots of happiness and strength as you face your own battles. You will be in my prayers.",
        ],
    },
    {
        "id": "vesna",
        "group": "retreats",
        "name": "Vesna, Serbia",
        "paras": [
            "Dear Milica, as I’ve already mentioned, I received everything I came for at the retreat. Just reading the program presentation PDF was completely clear to me, and from it I extracted my primary goal: cleansing my body, mind, and soul—and that’s exactly what happened. Along the way, I also gained a few life lessons from interacting with certain people, for which I’m especially grateful. I was “awake” the entire time, and in that state one sees oneself first and foremost—and then others—very clearly.",
            "Basically, I have nothing but praise for you, without a single suggestion. I’m extremely thankful to have met you and to have witnessed firsthand that your stories aren’t just stories—but that you truly live everything you teach. You taught us best by example—first how to treat ourselves, then others, and life in general. You yourself are an inspiration to me on that path! You’re amazing—just stay the way you are! And your parents are wonderful too.",
            "Body detox – I never felt hungry at any point. I cleansed so much, and that kind of diet was very pleasant for me—especially for my stomach. Anyone could eat that way daily, as long as someone else prepared it.",
            "What I implemented thanks to the retreat: combination of foods; gratitude every time I eat; fasting on Wednesdays and Fridays; half a liter of warm water as soon as I wake up; one full day of fasting monthly at first, and if all goes well—weekly.",
            "I can tell you that I sometimes have my lunch late and then totally forget to eat in the evening—and that’s great, because it never could have happened before. Also, my taste has become so much more refined and I enjoy food so much more. Your intestinal detox supplements are fantastic. God willing, may you continue the retreats—and may I be in a position to participate again in the future.",
            "Detox of mind and soul – early bedtime and early awakening! Wonderful experience—first time I’ve ever had it. Morning exercises were the most beautiful moments. I managed to slip into meditative states that I haven’t been able to achieve on my own in years. Unless I was talking to people about the current challenges in my life, I didn’t think about or feel fear and sadness at all. It just helped me realize that life can flow differently—and to make self-care a priority.",
            "The beautiful surroundings we were in also made a difference—regardless of the bad weather, everything there was deeply relaxing. And some wonderful people with so much experience, beautiful and inspiring stories, lovely human moments, love in the air—it felt like I was in zen. And of course, the hair detox treatment—such a wonderful experience!",
            "That’s about it. I’m looking forward to the next retreat if I’m able to come. Sending you a big hug!",
        ],
    },
    {
        "id": "dragana",
        "group": "retreats",
        "name": "Dragana, Austria",
        "paras": [
            "My expectations were surpassed after this detox program, and I am extremely satisfied. I carried away so many beautiful impressions and learned a lot about myself—discovering the deep hidden strength within me to carry on through life.",
            "Beyond the changes in my diet, the aspect of looking inward had a profound impact on me.",
            "The team, led by you Milica, was exceptional and truly commendable. As the organizer and visionary, I take my hat off to you.",
            "That’s all from me in a few words—I hope we meet again sometime in this life and dimension.",
        ],
    },
    {
        "id": "gaga",
        "group": "retreats",
        "name": "Gaga",
        "paras": [
            "Detox retreat – surprisingly life-changing. When my sister invited me to join her on a short vacation to Pula, I didn’t think twice – I said yes without even asking what the plan was. I simply got in the car and went along for the ride, not knowing what awaited me. Somewhere along the way, she mentioned we were going on a detox retreat. I didn’t even know what that meant. She told me we’d be drinking only freshly squeezed juices, with no solid food at all.",
            "I looked at her, a bit skeptical, and said, “You can do that – I won’t.” Just the thought of not eating made me feel frustrated. But we arrived, and were warmly welcomed by the lovely Milica – our beautiful guide – and the other amazing participants.",
            "To be honest, in that moment, I wanted to go straight back home to Austria. The first and second days were incredibly hard for me, knowing how I had been eating before. But day by day, something shifted. My body slowly adapted to the juices, and I started feeling better and better.",
            "Looking back now, I just want to say how grateful I am – first to my sister, for bringing me there, and then to sweet Milica, who supported me every step of the way. Thank you from the bottom of my heart.",
            "This experience truly changed my life. Juices have become part of my daily routine. Meat is no longer in my diet. Gluten is disappearing as my body naturally rejects it. Desserts are a thing of the past. I feel lighter, more energized, and deeply connected to my health.",
            "From my personal experience, I wholeheartedly recommend this detox retreat to anyone who wants to bring their body and mind into a state of peace and balance. Give your body the gift of healing, nourish it with pure antioxidants, and it will thank you – you’ll see results sooner than you expect.",
            "Wishing everyone good health, peace, and God’s blessings. With love, Gaga.",
        ],
    },
    {
        "id": "mirna",
        "group": "retreats",
        "name": "Mirna",
        "paras": [
            "I would love to share my personal experience with the detox retreat led by Milica. I was a participant in the very first retreat held near Zadar. At that time, my health was significantly affected by entering menopause and the intensified symptoms that came with it. I only knew one thing – I had to change something. Nutrition was the key.",
            "I reached out to Milica and arranged to join the juice detox retreat. She also recommended that I slowly transition to a raw diet even before arriving, which I did. After that first detox, my health gradually improved, and I continued with a raw food lifestyle. It turned out to be the best decision I ever made.",
            "A year later, I joined another detox retreat, this time at the feet of Mount Rtanj. I arrived there already healthy and full of energy. This is a recommendation to anyone who wants to do something truly meaningful for themselves – to give their body what it truly deserves.",
            "Milica’s detox program is complemented by other deeply nourishing activities like yoga, meditation, a day of contemplation/silence, sound baths, and more. One thing is certain: after a detox retreat with Milica, you don’t return home the same. You return awakened, refreshed, empowered, and ready for a healthier new life.",
            "I am deeply grateful for this experience.",
        ],
    },
    {
        "id": "daniel",
        "group": "body",
        "name": "Daniel",
        "paras": [
            "Dear Milica, I have just completed my 15-day detox program, and in my view, it was a huge success. I lost 12.5 kg over two weeks—but that wasn’t my main goal. My priority was cleansing my body. As an unexpected benefit, my hemorrhoids completely disappeared—which made me even happier.",
            "Now I feel lighter—both at work and during my private daily activities. My mood has improved significantly, and overall I feel renewed for the journey ahead. I believe I did the right thing for myself.",
            "Thank you very much for all your advice and support throughout the detox program. Wishing you all the best.",
        ],
    },
    {
        "id": "lidija",
        "group": "body",
        "name": "Lidija, Macedonia",
        "paras": [
            "Dear Milica, we successfully completed the detox two days ago, and I just want to thank you once again — this is truly one of the best things we’ve ever done in our lives.",
            "We’re feeling so much better, and both my husband and I have noticed significant improvements in our health. With gratitude.",
        ],
    },
    {
        "id": "marija",
        "group": "body",
        "name": "Marija, Serbia",
        "paras": [
            "Dear Milica, I would like to share my experience after completing the 15-day detox program. It was truly unforgettable.",
            "Only during the first two days I felt a slight headache, but after that, I felt better and better with each passing day. I felt light, uplifted, and full of energy, filled with confidence and inner peace. My body feels completely renewed—no more bloating, no more sweating, no unpleasant odors. My eyes are glowing, and my skin is radiant. I lost 5 kg.",
            "Alongside the detox, I also quit smoking after 30 years. No more cigarettes or smoke. I’m proud of myself, and I’m so grateful to you, Milica, for awakening in me the will to persevere. Thank you.",
            "I truly recommend this to everyone. You won’t feel hungry for a single moment—your soul will be full.",
        ],
    },
    {
        "id": "ivan",
        "group": "body",
        "name": "Ivan, Serbia",
        "paras": [
            "I finished the 15-day detox program yesterday, and today is my first day post-detox. My stomach has shrunk significantly, and I’m not feeling hungry. I’m slowly reintroducing foods and trying to eat as healthily as possible.",
            "The last 5 days were the hardest for me, but I made it through. I didn’t feel a major difference in strength or energy, but something incredible happened—my sense of smell came back after a year and a half, and I lost 8 kg.",
        ],
    },
    {
        "id": "maki",
        "group": "body",
        "name": "Maki",
        "paras": [
            "Today I’m finishing the 10th day of the detox, and I want to share my impressions. I’m very satisfied—I feel lighter, and I didn’t have strong hunger cravings. Whenever I felt hungry, I just drank a bit more juice and water, and that was enough.",
            "I noticed my hair isn’t falling out anymore, which had been quite noticeable lately when I combed and washed it. I don’t feel bloated at all—I think I’ve kind of “deflated.”",
            "I didn’t experience any negative side effects, just more frequent trips to the bathroom, and that’s it. I hope that after the remaining 5 days, I’ll see changes in my facial skin too, because that’s a weak spot for me. I can already see some improvements, but I want more.",
            "Maybe the detox was a bit easier for me since I’ve long avoided dairy, meat, and coffee, and I’m not a smoker. I also didn’t crave sweets, which makes me very happy.",
            "I definitely feel more beautiful and satisfied, and it means a lot to me. Somehow, God sent you at exactly the right time.",
        ],
    },
    {
        "id": "jelena-body",
        "group": "body",
        "name": "Jelena",
        "paras": [
            "Good morning, sunshine! I just want to thank you for your support and the incredible transformation of my gastrointestinal tract. I am absolutely thrilled!",
            "Did you know that I used to be constipated for 5 days straight, and now I go after every meal? Pure happiness!",
            "I truly stuck to the juice cleanse for 5 days, and then continued drinking juices in the morning while eating as usual afterwards.",
            "It’s not about the food — healthy or less healthy — or whether I lost a few kilos or not, because that didn’t matter to me. What matters is this energy! Sharing knowledge, experience, advice, good vibes, and smiles!",
        ],
    },
    {
        "id": "nikola",
        "group": "body",
        "name": "Nikola",
        "paras": [
            "Dear everyone, today I finished the 15-day program. Probably the biggest experience of my life. I researched and informed myself for a long time, but no one brought me closer to all this like Milica did. After watching the first video for just 5 minutes, I knew this was exactly what I wanted, and I immediately committed and dove in.",
            "Was it easy? No. Every day was a day of its own, and I remember each one crystal clearly. People started noticing changes after just a few days, but what mattered to me was how I felt—and I felt, and still feel, great.",
            "My teeth suddenly look whiter, my skin fresher, and I feel alive from head to toe. My entire being has been reactivated. I brought my weight to my ideal of 80 kg. I have the energy and strength I had when I was actively involved in sports.",
            "This is a serious drill—both physical and mental. Big thanks and respect to everyone who completed the program and motivated me, and especially to the wonderful Milica who was a huge support. Most of all, I want to thank my wife for putting up with me, and my son.",
            "The feeling is incredible—like lifting the Wimbledon trophy. Keep going, don’t give up. Only now do I realize how much my soul longed for this kind of freedom and peace.",
        ],
    },
    {
        "id": "danijela",
        "group": "body",
        "name": "Danijela",
        "paras": [
            "After the detox, I gained a lot more energy, especially after my activities with the kids. My skin is much better, the pimples I constantly had on my chin have cleared up, and mentally I feel much better… Before this, I had read a lot about food because of my skin problems and bought various tinctures, teas, and other things, but they didn’t really bring results. So now I see this as a real opportunity to do something quality for myself. I plan to do the detox again in the summer when seasonal fruits are available. I tried coffee, but it just doesn’t work for me anymore, even though I used to be such a coffee addict—I could drink it all the time without realizing how much harm it actually does. Thank you for the advice and guidelines that are so helpful for our lives.",
        ],
    },
    {
        "id": "nadica",
        "group": "body",
        "name": "Nadica",
        "paras": [
            "The first 3 days were tough for me, but after that, everything got easier. Believe me, people; I realized how I was poisoning my body all this time. Not to mention that now I am more organized, balanced, everything in my life is in order. Milica changed me mentally as well. I believe only in her, but if you want to succeed, you have to surrender. Fight for your health, and this is exactly the fight that lasts only 15 days. I lost 7 kg, healthily!",
            "I have so much to tell you, but I will leave it to you to experience this adventure yourself.",
            "And I must not forget one piece of advice from me. I was someone who took a handful of vitamins during the day. While on detox, I realized what a mistake I made. I was ruining myself like that. Thanks to Milica for showing me that the body can only heal itself with our help. Relax and take it easy.",
        ],
    },
    {
        "id": "svetlana",
        "group": "body",
        "name": "Svetlana",
        "paras": [
            "This intestinal detox, dear Milica, cleanses both physically and mentally! It is demanding, but the benefits are undeniable: boosting with pure vitamins every hour, enhancing the effect with herbal tinctures and blends, and your psychological support throughout the entire process. Only dear God could have guided me so wonderfully in choosing when, how, and with whom to do my first intestinal detox. Thank you immensely.",
        ],
    },
    {
        "id": "aleksandra",
        "group": "body",
        "name": "Aleksandra, Serbia",
        "paras": [
            "To anyone who wants to get rid of burdens, cleanse toxins, and relieve sinuses and headaches... I highly recommend this phenomenal detox program. You’re never hungry, and you’re nourished with perfect food. This experience will further clear your senses and a good taste for healthy living will become your new standard. Thank you so much, Milica.",
        ],
    },
    {
        "id": "jasmina",
        "group": "body",
        "name": "Jasmina",
        "paras": [
            "Milica is a soul, light, energy, vibration, color, love, and so much more. She brought light into my cleansing journey with the 15-day detox program, her clear ringing voice like Tinker Bell. Thank you from the bottom of my heart!",
            "The rebirth I experienced after the program feels like I am a completely new me—someone who stands behind her words and actions, who expresses herself without fear of being verbally hurt or mocked, who chooses her time and surrounds herself only with positivity, which I was born for, as are we all.",
            "Let us discover love, love ourselves, and be love.",
        ],
    },
    {
        "id": "ljupka",
        "group": "body",
        "name": "Ljupka, Germany",
        "paras": [
            "Dear Milica, thank you for existing! In just 15 days on the detox program, I lost 10 kg. I'm so happy I decided to take this path. Above all, thank you for your support and motivation – it meant so much to me. And thank you for teaching me how to eat healthy. I feel wonderful. Thank you for everything.",
        ],
    },
    {
        "id": "ana",
        "group": "body",
        "name": "Ana",
        "paras": [
            "My stomach doesn’t hurt at all anymore – honestly, I didn’t expect such a big improvement! Thank God I found you and thank you for everything! You can definitely say that detox truly helps with irritable bowel syndrome and various other digestive issues. I’m now following the nutrition plan and sticking to it. Warm regards.",
        ],
    },
    {
        "id": "jovana",
        "group": "body",
        "name": "Jovana",
        "paras": [
            "I just wanted to let you know that my grandfather successfully completed the detox program and is feeling great at 82 years old. He had been suffering from severe pain in his right hip and knees, was placed on a waiting list for hip surgery, and had been taking various pain medications that didn’t help—plus, he didn’t want to go through with the surgery.",
            "After completing the program, his walking has drastically improved. He no longer feels such intense pain or weakness in his knees. All my recommendations go to you and your program.",
        ],
    },
    {
        "id": "ivana",
        "group": "body",
        "name": "Ivana",
        "paras": [
            "Good day, Dear Milica, I am absolutely thrilled with the detox program. I feel lighter, more uplifted, and in a better mood. I even forget to take my regular medications. My main focus now is on what healthy meals to prepare. So far, I’ve lost 4 kg. Detox entered my life at exactly the right moment, and I am endlessly grateful to you.",
        ],
    },
    {
        "id": "mirjana",
        "group": "body",
        "name": "Mirjana",
        "paras": [
            "Dear Milica, my husband and I completed your detox program. It wasn’t nearly as hard as I feared – we made it through! Freshly squeezed juices really can replace a full meal. After just a few days, I noticed that I was sleeping better, and both of us experienced significantly less bloating.",
            "Surprisingly, I didn’t have my usual headaches from skipping coffee, and overall, I had plenty of energy throughout the program. Most importantly, my husband’s blood test and liver results improved significantly after your detox program.",
            "Our awareness about healthier eating and lifestyle choices has truly been elevated to a new level thanks to your detox guidance. All in all – it was an excellent experience! We will definitely repeat the detox again in the next 6–12 months. Thank you so much for your constant help and support throughout the entire process.",
        ],
    },
    {
        "id": "ziko-body",
        "group": "body",
        "name": "Žiko",
        "paras": [
            "Dear Milica, I would like to share my positive experience after completing the detox programs for the intestines, kidneys and bladder, and liver and gallbladder. The detox brought clear benefits not only to my body, but also to my mind and overall transformation—both physical and spiritual.",
            "The intestinal cleanse felt like a refreshing new beginning. After spending some time focusing on a fiber-rich, raw food diet, I decided to try the colon detox. Afterward, I felt lighter and more energized. My digestion improved, my vitality increased, and I noticed greater mental clarity.",
            "The kidney and bladder cleanse was another important step on my journey toward a healthier lifestyle. Thanks to this detox and the support it gave my kidneys, I experienced a noticeable boost in energy. The feeling of internal cleansing didn’t just bring physical relief—it also brought a deep sense of wellbeing in daily life, along with a growing sense of gratitude to God.",
            "The liver and gallbladder detox was more challenging, especially due to the taste of the tonic. But with your help, Milica, and your explanations about its importance and effectiveness, I found the strength to push through. I knew it would improve my metabolism, help restore balance in digestion, and allow me to dissolve the stones in my gallbladder. Understanding the vital role of the gallbladder made this detox particularly meaningful to me.",
            "Overall, this detox program helped me revitalize myself from within—physically, mentally, and spiritually. I feel healthier in body, clearer in mind, more emotionally balanced, and spiritually stronger. This journey reminded me of how important it is to listen to our bodies and give them the care they truly deserve—and how essential it is to remain grateful to God for life itself. I thank Him for leading me to Milica, without whom I could not have gone through this transformative experience and program—one that truly cannot be described in words, but must be lived.",
            "My advice to anyone considering their health and well-being is this: make detox a regular part of your life—but be sure to consult with a professional first to find the approach that suits you best. Talk to Milica Vujić—a woman and an angel—who stood by me through every step of the detox. With her support, guidance, encouragement, and clear expert explanations, everything became so much easier.",
            "I want to sincerely thank Milica—first and foremost—for her patience, understanding, expertise, spiritual depth, and the love she gives so selflessly. Detox is truly a gift to the body, mind, and soul—one that is worth every effort.",
        ],
    },
    {
        "id": "nemanja",
        "group": "body",
        "name": "Nemanja",
        "paras": [
            "Dear Milica, I’ve just completed a fifteen-day full body detox program, and the results have been absolutely amazing. I feel so good that I don’t want to stop, so I plan to continue with the juices in the coming period. I have more energy, I sleep better but also shorter—which is unimaginable for me—and my level of concentration and focus throughout the day is incredibly high. What was also very important to me is that I lost only 2 kg during the entire 15 days. I mention this because I was already quite slim before the program and didn’t have issues with excess weight.",
            "I feel like I’ve given my body a much-needed break and a thorough internal shower, and knowing the toxic world we live in today, this is definitely a program I’ll be doing regularly in the future—because I don’t want this amazing feeling to stop.",
            "Thank you once again for your support and all your advice.",
        ],
    },
    {
        "id": "bojana-body",
        "group": "body",
        "name": "Bojana",
        "paras": [
            "The first changes I noticed were in my energy levels. I was sleeping only about 5 hours a day and simply couldn’t sleep any longer. I would wake up full of energy, and throughout the day I didn’t feel sleepy or tired at all. I also felt relief and lightness in my stomach. The cramps and inflammation from chronic gastritis—which had flared up shortly before the detox—gradually became milder, and by the 15th day of the detox, the inflammation was completely gone.",
            "My skin also became much clearer and softer. For me, the detox was a great RESET—not just physically, but also mentally and spiritually—and I will definitely be doing it again every year.",
        ],
    },
    {
        "id": "milena",
        "group": "scalp",
        "name": "Milena, Serbia",
        "paras": [
            "It’s amazing! My hair is back to life and it’s very shiny. It started returning to my childhood curls! I am starting to use it on my kids’ hair. It is making their hair so fluffy, moist and it has become lighter. I can feel my scalp is very clean and I stopped using any kind of conditioners or styling products, which is something I couldn’t do without until now, as I have been using them since I was a child!",
        ],
    },
    {
        "id": "sonia",
        "group": "scalp",
        "name": "Sonia, Switzerland",
        "paras": [
            "My hair was very thin, unhealthy, dull and it was constantly falling. I had a super oily scalp and very dry ends. I had to use millions of products like conditioner and oils just to keep my hair looking decent. I stopped using any chemical products and went all natural and I came across “I’m Resource”. After the first detox session my hair was very huge and it was very dry and rough, however it had a shine to it even though I did not apply any masks or oils on it. My scalp felt super clean and it was very shiny. I felt my hair was very light, it wasn’t weighed down like it used to be. I used the “I’m Resource” on my hair and skin and I started seeing detoxification signs on my skin as well. Ever since I was a child I suffered from chronic eczema and within 2 weeks the eczema on my face was gone. My skin is looking amazing. My hair is the healthiest I have ever seen it. My hair is getting lighter and lighter and I’m getting my healthy non-frizzy curls I used to have when I was a child.",
        ],
    },
    {
        "id": "diana",
        "group": "scalp",
        "name": "Diana, Germany",
        "paras": [
            "The curls are more defined and I feel my hair has more volume! With every shower a new hair style!",
        ],
    },
    {
        "id": "paola",
        "group": "scalp",
        "name": "Paola, Slovenia",
        "paras": [
            "My hair got lighter especially with the hair detox. It’s like I never seen it before! My hair became more straight and much more softer. It’s like I made a blow dry. For me my hair is naturally curly and before the treatment it was very frizzy and I had to put conditioner and serum to keep it under control. Now just shampoo.",
        ],
    },
    {
        "id": "jelena",
        "group": "harmonyum",
        "name": "Jelena",
        "paras": [
            "For all of you looking to do something good for yourself, I recommend you to try Milica’s magical healing techniques. She will shake your soul up and make you feel calm, nurtured and enough. This is coming from the skeptical me, who tried it only after a person I trust unconditionally recommended it.",
        ],
    },
    {
        "id": "roza",
        "group": "harmonyum",
        "name": "Roza, Qatar",
        "paras": [
            "My session lasted one hour; I was super relaxed throughout the hour, mindful of even small detail around me, on me. I felt a really warm sensation in my heart as if I bathed my heart in warm water, it felt really good! I didn’t want this sensation to stop. That first night and actually all following nights, I am going to bed totally passed out, a sleeping reaction I never had, and during the day I find myself super calm and quiet—again not typical me.",
        ],
    },
    {
        "id": "milos",
        "group": "harmonyum",
        "name": "Milos, Serbia",
        "paras": [
            "Dear Milica, my intention with this letter is to express my gratitude for the benefits of Harmonyum and to share the truth—my truth, as I have experienced and lived through the treatment.",
            "First and foremost, I’ll begin with the reason why we all do anything in life. In my case, it was the desire to improve my condition that led me to try this treatment. I went in without knowing where I was going or what I was doing. Fortunately, I ended up with a woman whose intention is pure and sincere, and who has the genuine desire to share her knowledge for the greater good of all.",
            "I can't compare this to other similar treatments or the qualifications of others, but there are a few things I know for certain: Harmonyum will not harm or hurt you—in fact, it is a gentle inflow of new energy in the body, often felt as subtle warmth in various organs. Sometimes the sensation is stronger, sometimes softer—I simply know it by how I feel. It brings a sense of relief and leaves you with a feeling of positive energy and strength after the treatment.",
            "Let’s be clear—this is not a magical cure that will make all your worries and problems disappear after a single session. True healing takes much more than that. But Harmonyum definitely does well.",
            "During the session, I completely let go—as if I were receiving a massage. But for me, it is also a prayer, a cleansing, and a deeply positive experience. It has had positive effects on heart rate variability, and on Total Body Strength/Life Power. I happened to undergo testing as part of my training, and the results were excellent—almost perfect.",
            "With gratitude and respect, warm regards.",
        ],
    },
    {
        "id": "zoran",
        "group": "harmonyum",
        "name": "Zoran",
        "paras": [
            "This morning after I got up, I felt like I was flying. The point is, I feel incredibly light while moving. The sensation is beautiful, and it's exactly what you said — the level of consciousness is rising. Yesterday’s treatment, besides being pleasant, also eliminated the pain in my lower back.",
        ],
    },
]


def _by_id():
    return {item["id"]: item for item in REVIEWS}


CYCLE = ["cila", "diana", "zoran", "lidija", "milena"]


def _text(item, lang):
    if lang == "sr":
        row = SR[item["id"]]
        return row["name"], row["paras"]
    return item["name"], item["paras"]


def _initials(name):
    person = name.split(",")[0].strip()
    parts = [part for part in person.replace(" and ", " ").replace(" i ", " ").split() if part]
    if len(parts) >= 2:
        return (parts[0][0] + parts[1][0]).upper()
    return person[:1].upper()


def _card(item, lang="en", excerpt=False, featured=False):
    name, paras = _text(item, lang)
    shown = paras[:1] if excerpt else paras
    body = "".join(f"<p>{html.escape(p)}</p>" for p in shown)
    klass = "review-card review-card--home reveal" if featured else "review-card reveal"
    return (
        f'<article class="{klass}" id="{html.escape(item["id"])}">'
        f'<span class="review-mark" aria-hidden="true">“</span>'
        f"<blockquote>{body}</blockquote>"
        f'<p class="review-who"><span class="review-initials">{html.escape(_initials(name))}</span>'
        f"<span>{html.escape(name)}</span></p>"
        f"</article>"
    )


def _feature(lang):
    lookup = _by_id()
    slides = []
    for i, rid in enumerate(CYCLE):
        name, paras = _text(lookup[rid], lang)
        current = " is-on" if i == 0 else ""
        slides.append(
            f'<blockquote class="review-feature-slide{current}" data-review-slide>'
            f"<p>{html.escape(paras[0])}</p>"
            f'<cite>{html.escape(name)}</cite>'
            f"</blockquote>"
        )
    label = "Istaknuta iskustva" if lang == "sr" else "Featured words"
    return (
        f'<figure class="review-feature" data-review-cycle aria-label="{html.escape(label)}">'
        f'<span class="review-mark" aria-hidden="true">“</span>'
        f'{"".join(slides)}'
        f"</figure>"
    )


def page_body(lang="en"):
    sr = lang == "sr"
    title = "Iskustva i utisci" if sr else "Testimonials and Reviews"
    kicker = "Pisma srca" if sr else "Letters from the heart"
    lead = (
        "Reči ljudi koji su učestvovali u retreat programima, programima čišćenja, tretmanima kose i Harmonyum tretmanima."
        if sr
        else "Words from people who joined the retreats, cleanses, hair treatments, and Harmonyum treatments."
    )
    jump = []
    sections = []
    for key, en_label, sr_label in GROUPS:
        label = sr_label if sr else en_label
        jump.append(
            f'<a class="reviews-jump-{key}" href="#{key}">'
            f'<span class="reviews-dot" aria-hidden="true"></span>{html.escape(label)}</a>'
        )
        cards = "".join(_card(item, lang) for item in REVIEWS if item["group"] == key)
        sections.append(
            f'<section class="review-group review-group--{key}" id="{key}">'
            f"<h2>{html.escape(label)}</h2>"
            f'<div class="review-list">{cards}</div>'
            f"</section>"
        )
    return f"""
<section class="reviews-page">
  <header class="reviews-head">
    <span class="reviews-ring reviews-ring--a" aria-hidden="true"></span>
    <span class="reviews-ring reviews-ring--b" aria-hidden="true"></span>
    <p class="reviews-kicker script">{html.escape(kicker)}</p>
    <h1 class="title-teal">{html.escape(title)}</h1>
    <p class="reviews-lead">{html.escape(lead)}</p>
    <nav class="reviews-jump" aria-label="{html.escape(title)}">{"".join(jump)}</nav>
  </header>
  {_feature(lang)}
  {"".join(sections)}
</section>
"""


def home_section(lang="en", href="testimonials.html"):
    sr = lang == "sr"
    title = "Iskustva i utisci" if sr else "Testimonials and Reviews"
    kicker = "Pisma srca" if sr else "Letters from the heart"
    lead = (
        "Nekoliko reči ljudi koji su bili sa nama."
        if sr
        else "A few words from people who have been with us."
    )
    more = "Sva iskustva i utisci" if sr else "Read all testimonials and reviews"
    lookup = _by_id()
    cards = "".join(_card(lookup[rid], lang, excerpt=True, featured=True) for rid in FEATURED)
    return f"""
<section class="home-reviews">
  <div class="wrap">
    <p class="reviews-kicker script">{html.escape(kicker)}</p>
    <h2 class="title-teal">{html.escape(title)}</h2>
    <p class="reviews-lead">{html.escape(lead)}</p>
    <div class="review-list review-list--home">{cards}</div>
    <p class="reviews-more"><a class="pill" href="{html.escape(href)}">{html.escape(more)}</a></p>
  </div>
</section>
"""
