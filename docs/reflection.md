# Reflection

## Why I pivoted from food to student housing

Because I though food was too generic.. (Pivot: [`a6f494e`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/a6f494e), [transcript line 352](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L352))

## What spec-driven development did well

I mean honestly I think it was a waste of time I think the main thing you are doing is answering questions and not building which is the mostimportant part but I do think it i good to have a better idea to build than to jump right into it.

Another thing I learned from this project was how to, although I thought it was kind of unnecessary how you needed to answer a bunch of questions the AI wanted to give you the project, I did find it helpful to find the overall respect of the project, understand the nitty gritty parts of it, so you probably didn't even think about. From my perspective, I usually just jump right into it and I thought that was a good approach, but now looking at this of a kind of like a project based standpoint, learning about like the nitty gritty situations of the overall project is definitely helpful in a sense. There's probably some stuff that you don't even think of and when the AI agent is grilling you on what you want to build is a lot more helpful than jumping right into it. (For example, question H2 on how rent is shown: [transcript line 383](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L383), which became the rent check in [`db/schema.sql` line 44](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/db/schema.sql#L44).)

H6's question about making the experience phone-first made me realize I had been thinking about the product from a desktop perspective, when most users will likely discover, browse, and interact with it on their phones. H5's suggestion to replace "Decide for me" with roommate matching made me realize that users may want guidance and compatibility insights rather than having choices made entirely for them. (H6: [transcript line 407](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L407); H5: [transcript line 401](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L401).)

Working with the agent to build the House Hunt feature was much faster than I expected. It was able to translate the issue requirements into a functional implementation within a few iterations, which helped me focus more on refining the user experience than building everything from scratch. While it didn't work perfectly on the first try, the initial version captured most of the intended functionality, and the fixes were relatively minor compared to starting manually. (House hunt: [`issues/13-house-hunt.md`](../issues/13-house-hunt.md), built in [`a598100`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/a598100), then [`325aece`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/325aece).)


## Where the AI got things wrong or needed me to step in

The floor plans, filters and buttons needed fixing ([`5cd0510`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/5cd0510), [`421e500`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/421e500), [`e218321`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/e218321); see [`defects.md`](defects.md)).

But overall based on the project, humans still need to be in the loop, as you can see in the defects there were certain things that I had a vision of, but the AI didn't complete automatically, so I think humans should always be included because they understand the vision and AI doesn't. Like you said in class, AI should be used as a tool to help you move things more quickly. As you can see this AI project moved things very quickly but I didn't look at my overall vision. So the human aspect is such a huge, important part.

I had pictured a clean, top-down floor plan that resembled a real apartment layout with clearly defined rooms and proportions. Instead, the agent generated something that felt more conceptual and less architecturally accurate. I think it missed because my prompt focused more on the desired outcome than the specific visual constraints and details needed to produce a realistic floor plan. (Drawings added in [`65a539b`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/65a539b), fixed in [`5cd0510`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/5cd0510).)

There were several times when the agent went beyond what I asked, particularly when it started redesigning parts of the app's visual style instead of just implementing the requested feature. When that happened, I treated the output as a draft rather than a final solution and provided more explicit instructions about what should remain unchanged. Over time, I learned that being specific about scope was important to keep the agent focused. (Restyles: [`e9f4e50`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/e9f4e50), [`65a539b`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/65a539b), [`b68ef18`](https://github.com/josephnguyen010-prog/hokie-house-swiper/commit/b68ef18).)

Initially, I preferred plain buttons because they felt simple and predictable. When the agent suggested a drag-to-swipe interaction for housing, I was surprised because it conflicted with a decision I thought had already been made. However, instead of rejecting it immediately, I evaluated whether the new interaction better fit the housing search experience. It reminded me that the agent can sometimes surface alternatives I had not considered, even if I ultimately decide to stick with my original approach. (Q12, plain buttons: [transcript line 158](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L158); H6, drag-to-swipe: [transcript line 407](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L407).)


## What I would do differently

Yea I think there were too many parameters. I meant too many questions in the grill (33 questions in all: Q1 to Q20 for food and H1 to H13 for housing, in [`grill-transcript.md`](grill-transcript.md); some answered in batches, for example [line 59](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L59) and [line 117](https://github.com/josephnguyen010-prog/hokie-house-swiper/blob/main/docs/grill-transcript.md?plain=1#L117)).

If I were to use it, would I use it in new projects that I would do? Probably a little bit more but not as to the extent that this project is. I thought this project did ask too many questions and I think that takes away from like actually building the project. I think the joy of actually building a project is like going right into it and like building it but then again there are some important aspects of why you should understand the nitty gritty of it.

If I were to do the project again, I would spend more time providing detailed requirements and constraints before asking the agent to implement a feature. I found that the quality of the output was closely tied to how specific my instructions were. I would also review each issue and generated solution sooner, since catching misunderstandings early was much faster than correcting larger deviations later in the process.

I think the grill would have been more effective if it focused on a smaller set of high-impact questions, around five to eight per feature instead of asking about every possible aspect of the design. A shorter grill would have encouraged deeper reflection on the most important decisions without feeling repetitive or slowing down the development process. The larger number of questions sometimes made it difficult to distinguish between critical feedback and minor preferences.


## Would I use an AI coding agent this way again

Yes I think building is an essential part of learning and ai helps streamline that process.

I thought this was a really cool project to demonstrate on how AI models are affecting the world of code and software engineering. Overall I thought it was really cool on how we could build everything based on my thoughts.

Last thing I learned was how the projects in class relate to this last. I did learn a lot about SQL and how that relates to this project and how like Python works in the back and in the front end with HTML and JavaScript, things of that nature but overall really fun project.

## Pros and cons

**Pro:** The biggest advantage of building with an AI agent was the speed, since it could quickly turn ideas and feature requests into working prototypes that I could iterate on rather than build from scratch.

**Con:** The biggest disadvantage was that the agent sometimes made assumptions or changed parts of the design without being asked, which meant I had to spend time reviewing and correcting its output to keep the project aligned with my vision.
