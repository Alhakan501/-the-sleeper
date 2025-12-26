import reflex as rx
from typing import List, TypedDict, Optional
import asyncio
import json

# Responsive utility functions
def mobile_only(*children) -> rx.Component:
    """Show component only on mobile devices."""
    return rx.box(
        *children,
        display=["block", "block", "none", "none", "none"]
    )

def desktop_only(*children) -> rx.Component:
    """Show component only on desktop devices."""
    return rx.box(
        *children,
        display=["none", "none", "block", "block", "block"]
    )

class PageData(TypedDict, total=False):
    title: str
    text: str
    visual: str
    audio: str
    color: str
    text_color: str
    page_num: str | int
    is_cover: bool
    is_final: bool
    decoration: str
    author: str
    video_only: bool
    cover_image: str


class SpreadData(TypedDict):
    left: PageData
    right: PageData


def get_book_state():
    class CircularBookState(rx.State):
        current_spread: int = 0
        is_flipping: bool = False
        flip_direction: str = ""
        trigger_flip: int = 0
        narration_playing: bool = False
        auto_narration: bool = True
        show_toast: bool = False
        toast_message: str = ""
        
        # TTS related states
        is_speaking: bool = False
        speech_rate: List[float] = [1.0]  # List for Slider compatibility
        voice_name: str = ""
        tts_available: bool = True
        use_external_tts: bool = False  # Flag for external TTS
        
        # Speech synthesis instance (will be set in frontend)
        speech_synth_available: bool = True
        current_utterance: Optional[str] = None

        chapters = {
            '1': {'title':'King Nimrod','text': "In the forgotten dawn of the world, when the dust of creation still hung in the air, there walked a king named Nimrod. His shadow fell long across the lands of Shinar, for he was not merely a ruler of Babylon and Ur, but a hunter of titanic beasts and a binder of nations. His strength was whispered to be a gift from older powers, a forging of will and sinew that made the earth itself heed his command.",
                  'visual': "/Hailuo_Video_Use the uploaded portrait as t_452330726152622085(1).mp4"},
            '2': {'title':'The Declaration','text': "'You see the dome of the sky, how it arches over our dominion like a shield? We shall not live beneath it. We shall test its strength. Gather the brick and the bitumen. Kindle the kilns until their fire rivals the sunset. You will build for me a pillar, a mountain of our own making. Its peak will pierce the vault of heaven. We will ascend, not in spirit, but in stone and step, to gaze upon the realm of the gods… and to show them the face of their equal.' The mighty king so arrogantly declared. And thus began the construction of the tower of babel",
                  'visual': '/Hailuo_Video_452345255179689987.mp4'},
            '3': {'title':'idolotry','text': "The city stood alive with noise and color, yet hollow at its core. Statues rose higher than homes, carved by human hands and crowned with gold. Before them, the people gathered—kneeling, chanting, offering their hopes to stone that could neither hear nor respond. They had forgotten their Lord.",
                  'visual': '/Hailuo_Video_people worshiping idols_452476923630780417.mp4'},
            '4': {'title':'Persecution','text': "As the city's chants grew louder, a single voice refused to join them. And so he was persecuted. Yet even as he fled, the boy did not feel alone. In his heart was a certainty stronger than fear: the Lord he worshipped was not carved from stone, and could not be overthrown by men.",
                  'visual': '/grok-video-9efdc450-342b-403d-9a00-39e1e64d45b6.mp4'},
            '5': {'title':'The Cave','text': "After finding refuge in a cave, he entrusted his soul to the One who never sleeps. The boy laid himself down upon the rock. As his eyes closed, the weight of the world faded. In that quiet cave, far from idols and crowds, he fell into a deep sleep—unaware that this rest was not ordinary, and that time itself was about to pass him by.",
                  'visual': '/grok-video-543ee430-90ba-415c-9cc7-4d63c1f62d67.mp4'},
            '6': {'title':'Awakening','text': "He awoke. Not to the gentle murmur of a waking world, but to a silence so profound it roared in his ears. The air in the cave was stale, thick with the breath of forgotten ages. Stumbling into the light, he found a world utterly transformed. The vibrant, oppressive heat of Babylon was gone, replaced by a cooler, paler sun that cast long, unfamiliar shadows. Before him lay not a mighty empire, but its bones.",
                  'visual': '/Hailuo_Video_the character walking out of t_452332700512174081.mp4'},
            '7': {'title':'Ruins of Babylon','text': "As he wandered through the ruins, memories flooded back—not as fragments, but as a torrent. The once-mighty Tower of Babel, now reduced to rubble. The grand temples, their idols overturned and weathered. The bustling markets, now silent. He saw the ghost of the city he once knew, superimposed upon the ruins. And in that moment, he understood the price of pride and the consequence of turning away from the divine.",
                  'visual': '/grok-video-8f16a5cd-6562-43f8-a227-46287a5bedfa.mp4'},
            '8': {'title':'Remembrance','text': "Looking at the starry skies, He is reminded that the life of man is nothing but a fleeting dream.",
                  'visual': '/grok-video-a54e0a88-88dc-4d5f-85ca-40775b4007f3(1).mp4'},
        '9': {'title':'Al QADIR-The All Powerful','text': "As time passes ,Kingdoms Rise and Fall, Seasons change but the one thing that is certain is the  Lord God is 'Al QADIR'. Thus Concludes the story of the sleeper",
                  'visual': '/grok-video-eb1bc949-a3fa-493d-a4f2-23fe07d78e2b.mp4'},
        }

        # Book cover image URL - using a beautiful mystical cave/sleep theme
        cover_image = "https://images.unsplash.com/photo-1519681393784-d120267933ba?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80"
        
        # 0: Single cover "spread" – right page is empty/invisible
        # 1–9: Chapter spreads
        # 10: Final "The End" spread
        spreads: List[SpreadData] = [
            # Single cover "spread" with beautiful image
            {"left": {
                "title": "THE SLEEPER", 
                "text": "Retelling of 'Surah Al Khaf' ", 
                "visual": "",
                "cover_image": '/image(5).jpg',
                "audio": "",
                "color": "linear-gradient(135deg, rgba(30, 60, 114, 0.85) 0%, rgba(42, 82, 152, 0.85) 100%)",
                "text_color": "white",
                "page_num": "Cover", 
                "is_cover": True, 
                "decoration": "✨",
                "author": "Based on The Quran"
            },
             "right": {"title": "", "text": "", "visual": "", "audio": "", "color": "transparent", "text_color": "white"}},  # invisible
        ]
        
        # Chapter spreads: text left, full video right
        for i in range(1, 10):
            chap = chapters[str(i)]
            left_page: PageData = {
                "title": f"{i}: {chap['title']}",
                "text": chap["text"],
                "visual": "",
                "audio": chap["text"],  # Store text for TTS
                "color": "var(--gray-2)",
                "text_color": "var(--gray-12)",
                "page_num": i,
            }
            right_page: PageData = {
                "title": "",
                "text": "",
                "visual": chap["visual"],
                "audio": chap["text"],  # Store text for TTS
                "color": "black",
                "text_color": "white",
                "page_num": "",
                "video_only": True
            }
            spreads.append({"left": left_page, "right": right_page})
        
        # Final end spread
        spreads.append({
            "left": {"title": "The End", "text": "Thanks For Reading", "visual": "", "audio": "",
                     "color": "linear-gradient(135deg, #05060CFF 0%, #09030FFF 100%)", "text_color": "white", "page_num": "End", "is_final": True},
            "right": {"title": "", "text": "", "visual": "", "audio": "", "color": "transparent", "text_color": "white"}
        })

        @rx.var
        def total_spreads(self) -> int:
            return len(self.spreads)

        @rx.var
        def is_last_spread(self) -> bool:
            return self.current_spread == self.total_spreads - 1

        @rx.var
        def is_single_cover(self) -> bool:
            return self.current_spread == 0

        @rx.var
        def current_left_page(self) -> PageData:
            return self.spreads[self.current_spread]["left"]

        @rx.var
        def current_right_page(self) -> PageData:
            return self.spreads[self.current_spread]["right"]

        @rx.var
        def has_narration(self) -> bool:
            if not self.tts_available:
                return False
            left = self.current_left_page
            right = self.current_right_page
            left_text = left.get("text", "") or left.get("audio", "")
            right_text = right.get("text", "") or right.get("audio", "")
            return bool(left_text or right_text)

        @rx.var
        def narration_text(self) -> str:
            """Get the text to speak for current spread."""
            if not self.tts_available:
                return ""
            
            left = self.current_left_page
            right = self.current_right_page
            
            # For text pages, read the text
            if left.get("text", ""):
                return left["text"]
            # For video pages, use the audio field (which contains text)
            elif left.get("audio", ""):
                return left["audio"]
            elif right.get("audio", ""):
                return right["audio"]
            return ""

        @rx.var
        def should_play_narration(self) -> bool:
            return bool(self.auto_narration and self.has_narration and self.narration_playing)

        @rx.var
        def current_speech_rate(self) -> float:
            """Get speech rate as float from list."""
            return self.speech_rate[0] if self.speech_rate else 1.0

        # ------------------------------
        # TTS METHODS - Enhanced for Firefox
        # ------------------------------
        
        def start_narration(self):
            if not self.narration_text:
                return rx.call_script("")

            self.is_speaking = True
            self.narration_playing = True
            
            text_to_speak = self.narration_text
            rate = self.current_speech_rate
            
            return rx.call_script(
                f"""
                (function() {{
                    console.log("Starting TTS narration...");
                    
                    // Function to use Web Speech API
                    function useWebSpeechAPI() {{
                        if (!('speechSynthesis' in window)) {{
                            console.log("Web Speech API not available");
                            return false;
                        }}
                        
                        window.speechSynthesis.cancel();
                        
                        const utterance = new SpeechSynthesisUtterance({json.dumps(text_to_speak)});
                        utterance.rate = {rate};
                        utterance.volume = 1.0;
                        
                        // Get voices
                        const voices = window.speechSynthesis.getVoices();
                        if (voices.length > 0) {{
                            const englishVoice = voices.find(v => v.lang.startsWith('en'));
                            if (englishVoice) {{
                                utterance.voice = englishVoice;
                            }} else {{
                                utterance.voice = voices[0];
                            }}
                        }}
                        
                        utterance.onstart = function() {{
                            console.log("TTS started (Web Speech API)");
                        }};
                        
                        utterance.onend = function() {{
                            console.log("TTS ended (Web Speech API)");
                            setTimeout(() => {{
                                if (window.reflex && window.reflex.triggerEvent) {{
                                    window.reflex.triggerEvent("circular_book_state.tts_ended");
                                }}
                            }}, 500);
                        }};
                        
                        utterance.onerror = function(event) {{
                            console.error("Web Speech API error:", event);
                            // Try external TTS as fallback
                            useExternalTTS();
                        }};
                        
                        // Try to speak
                        try {{
                            window.speechSynthesis.speak(utterance);
                            return true;
                        }} catch (error) {{
                            console.error("Web Speech API speak error:", error);
                            return false;
                        }}
                    }}
                    
                    // Function to use external TTS (Google Translate TTS)
                    function useExternalTTS() {{
                        console.log("Trying external TTS...");
                        
                        // Clean text for URL
                        const cleanText = encodeURIComponent({json.dumps(text_to_speak)}.substring(0, 200)); // Limit text length
                        
                        // Create audio element
                        const audio = new Audio();
                        
                        // Use Google Translate TTS (free, no API key needed for small use)
                        // Note: This has limitations and may not work for very long text
                        audio.src = `https://translate.google.com/translate_tts?ie=UTF-8&client=tw-ob&tl=en&q=${{cleanText}}`;
                        
                        audio.onplay = function() {{
                            console.log("External TTS started");
                        }};
                        
                        audio.onended = function() {{
                            console.log("External TTS ended");
                            setTimeout(() => {{
                                if (window.reflex && window.reflex.triggerEvent) {{
                                    window.reflex.triggerEvent("circular_book_state.tts_ended");
                                }}
                            }}, 500);
                        }};
                        
                        audio.onerror = function() {{
                            console.error("External TTS failed");
                            alert("TTS not available. Please try using Chrome or Edge browser for better TTS support.");
                        }};
                        
                        // Try to play
                        audio.play().catch(function(error) {{
                            console.error("Audio play error:", error);
                            alert("Cannot play TTS. Please check browser permissions or try a different browser.");
                        }});
                    }}
                    
                    // First try Web Speech API
                    if (!useWebSpeechAPI()) {{
                        // If Web Speech API fails, try external TTS
                        useExternalTTS();
                    }}
                }})();
                """
            )

        def tts_ended(self):
            self.is_speaking = False
            self.narration_playing = False
            # Auto-flip to next spread after narration ends if not at end
            if self.auto_narration and not self.is_last_spread:
                rx.background(self.auto_flip_after_narration())

        async def auto_flip_after_narration(self):
            """Auto flip to next spread after narration ends."""
            await asyncio.sleep(0.5)  # Small pause after narration
            if not self.is_flipping and self.auto_narration:
                await self.flip_forward()

        def stop_narration(self):
            self.is_speaking = False
            self.narration_playing = False
            return rx.call_script(
                """
                (function() {
                    // Stop Web Speech API
                    if ('speechSynthesis' in window) {
                        window.speechSynthesis.cancel();
                        console.log("Web Speech TTS stopped");
                    }
                    
                    // Stop any audio elements
                    const audios = document.getElementsByTagName('audio');
                    for (let audio of audios) {
                        audio.pause();
                        audio.currentTime = 0;
                    }
                    
                    console.log("All TTS stopped");
                })();
                """
            )

        # ------------------------------
        # NAVIGATION
        # ------------------------------
        
        async def flip_forward(self):
            if self.is_flipping:
                return
                
            if self.current_spread < self.total_spreads - 1:
                self.is_flipping = True
                self.flip_direction = "forward"
                self.trigger_flip += 1
                
                # Stop any ongoing narration
                yield self.stop_narration()
                
                self.current_spread += 1
                await asyncio.sleep(0.8)
                self.is_flipping = False
                
                if self.auto_narration and self.has_narration:
                    yield self.start_narration()
            elif self.current_spread == self.total_spreads - 1:  # At the end
                self.is_flipping = True
                self.flip_direction = "forward"
                self.trigger_flip += 1
                
                # Stop any ongoing narration
                yield self.stop_narration()
                
                await asyncio.sleep(1.5)
                self.current_spread = 0  # Restart from beginning
                self.is_flipping = False

        async def flip_backward(self):
            if self.is_flipping or self.current_spread == 0:
                return
                
            self.is_flipping = True
            self.flip_direction = "backward"
            self.trigger_flip += 1
            
            # Stop any ongoing narration
            yield self.stop_narration()
            
            self.current_spread -= 1
            await asyncio.sleep(0.8)
            self.is_flipping = False
            
            if self.auto_narration and self.has_narration:
                yield self.start_narration()

        def jump_to_spread(self, idx: int):
            if not self.is_flipping and 0 <= idx < self.total_spreads:
                rx.background(self._jump_to_spread_with_narration(idx))

        async def _jump_to_spread_with_narration(self, idx: int):
            # Stop narration
            yield self.stop_narration()
            
            self.current_spread = idx
            if self.auto_narration and self.has_narration:
                await asyncio.sleep(0.6)
                yield self.start_narration()

        def toggle_narration(self):
            """Toggle narration on/off."""
            if self.narration_playing:
                return self.stop_narration()
            else:
                self.narration_playing = True
                return self.start_narration()

        def toggle_auto_narration(self):
            """Toggle auto-narration on/off."""
            self.auto_narration = not self.auto_narration
            if not self.auto_narration:
                self.narration_playing = False
                return self.stop_narration()
            else:
                self.toast_message = "Auto-narration " + ("enabled" if self.auto_narration else "disabled")
                self.show_toast = True
                # Auto-hide toast after 3 seconds
                rx.background(self.hide_toast_after_delay())
                return rx.call_script("")  # Return empty script

        async def hide_toast_after_delay(self):
            await asyncio.sleep(3)
            self.show_toast = False

        def close_toast(self):
            self.show_toast = False

        def change_speech_rate(self, rate: List[float]):
            """Change speech rate."""
            self.speech_rate = rate
            # If currently speaking, restart with new rate
            if self.is_speaking and self.narration_playing:
                # Stop and restart narration
                self.narration_playing = False
                self.is_speaking = False
                return [
                    self.stop_narration(),
                    rx.call_script("""
                        setTimeout(() => {
                            if (window.reflex && window.reflex.triggerEvent) {
                                window.reflex.triggerEvent('circular_book_state.restart_narration', {});
                            }
                        }, 100)
                    """)
                ]

        def restart_narration(self):
            """Restart narration with new rate."""
            if self.has_narration:
                self.narration_playing = True
                return self.start_narration()

        @rx.var
        def spread_indices(self) -> List[int]:
            return list(range(self.total_spreads))

    return CircularBookState


CircularBookState = get_book_state()


def create_page(page_data: PageData, is_left: bool = True) -> rx.Component:
    # Animation class based on flip state
    anim_class = rx.cond(
        CircularBookState.is_flipping,
        rx.cond(
            CircularBookState.flip_direction == "forward",
            rx.cond(is_left, "", " flipping-forward"),
            rx.cond(is_left, " flipping-backward", "")
        ),
        ""
    )

    # Determine if page is visible (not transparent)
    is_visible = page_data.get("color", "") != "transparent"
    
    # Special handling for cover page
    is_cover = page_data.get("is_cover", False)
    cover_image = page_data.get("cover_image", "")
    
    # Background style for cover page
    background_style = rx.cond(
        is_cover & (cover_image != ""),
        f"linear-gradient(rgba(0, 0, 0, 0.7), rgba(0, 0, 0, 0.5)), url('{cover_image}') center/cover no-repeat",
        page_data.get("color", "var(--gray-1)")
    )
    
    # Page content - different layout for video-only pages
    content = rx.cond(
        page_data.get("video_only", False),
        # Video-only page (right side)
        rx.box(
            rx.video(
                src=page_data["visual"],
                width="100%",
                height="100%",
                auto_play=True,
                muted=True,
                loop=True,
                controls=False,
                playing=True,
                object_fit="cover"
            ),
            position="absolute",
            top="0",
            left="0",
            width="100%",
            height="100%"
        ),
        # Text/image page (left side) - special layout for cover
        rx.vstack(
            # Cover decoration
            rx.cond(
                is_cover,
                rx.box(
                    rx.text("📖", font_size="4em", text_align="center"),
                    padding_bottom="1em"
                )
            ),
            
            # Title
            rx.cond(
                page_data.get("title"), 
                rx.box(
                    rx.heading(
                        page_data["title"],
                        size="1",
                        color=page_data.get("text_color", "white"),
                        text_align="center", 
                        font_weight="bold",
                        text_shadow="2px 2px 4px rgba(0,0,0,0.5)",
                        line_height="1.2"
                    ),
                    background=rx.cond(is_cover, "rgba(0, 0, 0, 0.6)", "transparent"),
                    padding=rx.cond(is_cover, "1em", "0"),
                    border_radius=rx.cond(is_cover, "10px", "0"),
                    width=rx.cond(is_cover, "80%", "100%")
                )
            ),
            
            # Decoration
            rx.cond(
                page_data.get("decoration"), 
                rx.text(
                    page_data["decoration"], 
                    font_size="2em", 
                    text_align="center",
                    color="gold",
                    text_shadow="1px 1px 2px rgba(0,0,0,0.5)"
                )
            ),
            
            # Main text
            rx.cond(
                page_data.get("text", "") != "", 
                rx.box(
                    rx.text(
                        page_data["text"], 
                        size="3", 
                        text_align="center", 
                        line_height="1.8",
                        color=page_data.get("text_color", "white"),
                        text_shadow=rx.cond(is_cover, "1px 1px 2px rgba(0,0,0,0.5)", "none"),
                        font_weight=rx.cond(is_cover, "medium", "normal")
                    ),
                    background=rx.cond(is_cover, "rgba(0, 0, 0, 0.6)", "transparent"),
                    padding=rx.cond(is_cover, "1.5em", "1em"),
                    border_radius=rx.cond(is_cover, "10px", "0"),
                    margin_y=rx.cond(is_cover, "1em", "0"),
                    width=rx.cond(is_cover, "85%", "100%")
                )
            ),
            
            # Video (for non-cover pages)
            rx.cond(
                ~is_cover & (page_data.get("visual", "") != ""), 
                rx.box(
                    rx.video(
                        src=page_data["visual"], 
                        width="100%", 
                        height="350px", 
                        auto_play=True, 
                        muted=True, 
                        loop=True, 
                        controls=False, 
                        playing=True
                    ),
                    padding="1em", 
                    flex="1"
                )
            ),
            
            # Author
            rx.cond(
                page_data.get("author"),
                rx.text(
                    page_data["author"], 
                    size="2", 
                    color="rgba(255,255,255,0.9)", 
                    font_style="italic", 
                    text_align="center",
                    text_shadow="1px 1px 2px rgba(0,0,0,0.5)",
                    margin_top="1em"
                )
            ),
            
            height="100%", 
            justify="center", 
            align="center", 
            spacing="4",
            padding="2em"
        )
    )

    return rx.box(
        content,
        rx.cond(
            is_visible & ~page_data.get("video_only", False) & page_data.get("page_num", "") != "",
            rx.box(
                rx.text(
                    f"Page {page_data.get('page_num', '')}", 
                    size="1",
                    color=rx.cond(
                        page_data.get("is_cover"), 
                        "rgba(255,255,255,0.7)", 
                        "var(--gray-8)"
                    ),
                    font_style="italic"
                ),
                position="absolute", 
                bottom="20px", 
                right=rx.cond(is_left, "20px", "auto"),
                left=rx.cond(is_left, "auto", "20px"),
                background=rx.cond(is_cover, "rgba(0,0,0,0.5)", "transparent"),
                padding=rx.cond(is_cover, "0.5em", "0"),
                border_radius=rx.cond(is_cover, "5px", "0")
            )
        ),
        # Special ornament for cover
        rx.cond(
            is_cover,
            rx.box(
                rx.text("✦", font_size="2em", color="gold", opacity="0.6"),
                position="absolute",
                top="40px",
                left="50%",
                transform="translateX(-50%)"
            )
        ),
        background=background_style,
        border_radius=rx.cond(is_left, "12px 2px 2px 12px", "2px 12px 12px 2px"),
        box_shadow=rx.cond(
            page_data.get("is_cover"), 
            "0 15px 50px rgba(0,0,0,0.5), inset 0 0 100px rgba(0,0,0,0.3)",
            rx.cond(
                is_visible,
                "inset 0 0 20px rgba(0,0,0,0.05)",
                "none"
            )
        ),
        height="550px",
        width="100%",
        position="relative",
        overflow="hidden",
        display=rx.cond(is_visible, "block", "none"),
        class_name=("page-left" if is_left else "page-right") + anim_class,
        transform_style="preserve-3d",
        backface_visibility="hidden",
    )


def book_spread_component() -> rx.Component:
    # Cover flip class for circular navigation
    cover_flip_class = rx.cond(
        CircularBookState.is_flipping & CircularBookState.is_last_spread & (CircularBookState.flip_direction == "forward"),
        " flip-to-cover", 
        ""
    )

    return rx.box(
        rx.hstack(
            # Left page (always visible except for transparent pages)
            create_page(CircularBookState.current_left_page, is_left=True),
            
            # Book spine (only show if not single cover)
            rx.cond(
                ~CircularBookState.is_single_cover,
                rx.box(
                    width="15px", 
                    height="550px",
                    background="linear-gradient(to right, var(--gray-9), var(--gray-11))",
                    box_shadow="inset -2px 0 8px rgba(0,0,0,0.4), inset 2px 0 8px rgba(255,255,255,0.1)",
                    z_index="10"
                )
            ),
            
            # Right page (only show if not single cover and page is visible)
            rx.cond(
                ~CircularBookState.is_single_cover,
                create_page(CircularBookState.current_right_page, is_left=False)
            ),
            
            spacing="0", 
            align="center", 
            border_radius="12px", 
            box_shadow="0 15px 50px rgba(0,0,0,0.25)",
            overflow="visible", 
            position="relative", 
            id="flipBook", 
            class_name="book-container" + cover_flip_class,
            transform_style="preserve-3d",
            perspective="1500px",
        ),
        
        # TTS status indicator
        rx.cond(
            CircularBookState.is_speaking,
            rx.box(
                rx.icon("volume-2", color="white"),
                " Narrating...",
                position="absolute",
                top="-40px",
                left="50%",
                transform="translateX(-50%)",
                background="var(--green-9)",
                color="white",
                padding="0.5em 1em",
                border_radius="20px",
                font_size="0.9em",
                display="flex",
                align_items="center",
                gap="0.5em",
                z_index="100"
            )
        ),
        
        position="relative", 
        width="900px", 
        height="570px", 
        margin="auto",
    )


def book_controls() -> rx.Component:
    """Mobile-only controls (without navigation buttons)"""
    return rx.hstack(
        # Spread info
        rx.box(
            rx.vstack(
                rx.text(
                    rx.cond(
                        CircularBookState.is_single_cover, 
                        "Cover",
                        rx.cond(
                            CircularBookState.is_last_spread, 
                            "The End", 
                            f"Chapter {CircularBookState.current_spread}"
                        )
                    ),
                    size="4", 
                    font_weight="medium"
                ),
                rx.text(
                    f"Spread {CircularBookState.current_spread + 1} of {CircularBookState.total_spreads}", 
                    size="2", 
                    color="var(--gray-9)"
                ),
                align="center"
            ), 
            padding_x="2em"
        ),
        
        # TTS Controls
        rx.hstack(
            rx.cond(
                CircularBookState.tts_available,
                rx.fragment(
                    rx.button(
                        rx.cond(CircularBookState.auto_narration, rx.icon("volume-2"), rx.icon("volume-x")),
                        rx.cond(CircularBookState.auto_narration, " Auto-TTS", " TTS Off"),
                        on_click=CircularBookState.toggle_auto_narration, 
                        variant="soft", 
                        size="3",
                        color_scheme=rx.cond(CircularBookState.auto_narration, "emerald", "gray")
                    ),
                    rx.cond(
                        CircularBookState.has_narration,
                        rx.button(
                            rx.cond(CircularBookState.is_speaking, rx.icon("pause"), rx.icon("play")),
                            rx.cond(CircularBookState.is_speaking, " Pause", " Play"),
                            on_click=CircularBookState.toggle_narration, 
                            variant="soft", 
                            size="3", 
                            color_scheme="violet"
                        )
                    ),
                ),
                rx.button(
                    rx.icon("volume-x"),
                    " TTS Unavailable",
                    variant="soft",
                    size="3",
                    color_scheme="gray",
                    is_disabled=True
                )
            ),
            spacing="2"
        ),
        
        justify="center", 
        spacing="4", 
        width="100%", 
        padding_bottom="2em",
    )


def desktop_navigation_buttons() -> rx.Component:
    """Desktop-only navigation buttons placed below the text"""
    return rx.hstack(
        rx.button(
            rx.icon("chevron-left"), 
            " Previous", 
            on_click=CircularBookState.flip_backward,
            is_disabled=CircularBookState.is_flipping | CircularBookState.is_single_cover,
            variant="soft", 
            size="3", 
            color_scheme="gray",
            width="150px"
        ),
        rx.button(
            rx.cond(
                CircularBookState.is_last_spread,
                rx.fragment(["Restart ", rx.icon("refresh-cw")]),
                rx.fragment(["Next ", rx.icon("chevron-right")])
            ),
            on_click=CircularBookState.flip_forward,
            is_disabled=CircularBookState.is_flipping,
            variant="soft", 
            size="3",
            color_scheme=rx.cond(
                CircularBookState.is_last_spread,
                "amber",
                "lime"
            ),
            width="150px"
        ),
        spacing="4",
        justify="center",
        padding_bottom="2em"
    )


def spread_indicator() -> rx.Component:
    return rx.hstack(
        rx.foreach(
            CircularBookState.spread_indices, 
            lambda idx: rx.box(
                rx.cond(
                    CircularBookState.current_spread == idx,
                    # Current spread indicator
                    rx.box(
                        rx.text("📖", font_size="1.5em"), 
                        padding="0.5em", 
                        background="var(--accent-3)",
                        border="2px solid var(--accent-7)", 
                        border_radius="8px", 
                        box_shadow="0 4px 12px var(--accent-8)"
                    ),
                    # Other spread indicator
                    rx.box(
                        rx.text(
                            rx.cond(
                                idx == 0, 
                                "Cover",
                                rx.cond(
                                    idx == CircularBookState.total_spreads - 1, 
                                    "End", 
                                    f"{idx}"
                                )
                            ),
                            font_size="1.2em"
                        ), 
                        padding="0.5em", 
                        background="var(--gray-3)",
                        border="1px solid var(--gray-6)", 
                        border_radius="6px", 
                        cursor="pointer",
                        _hover={
                            "background": "var(--accent-3)", 
                            "transform": "translateY(-2px)"
                        },
                        # on_click=lambda i=idx: CircularBookState.jump_to_spread(i)
                    )
                )
            )
        ),
        justify="center", 
        spacing="2", 
        padding_y="1em"
    )


def tts_settings_panel() -> rx.Component:
    return rx.cond(
        CircularBookState.tts_available,
        rx.box(
            rx.hstack(
                rx.text("Speech Speed:", size="2", color="var(--gray-11)"),
                rx.slider(
                    default_value=[1.0],  # Must be a list
                    min=0.5,
                    max=2.0,
                    step=0.1,
                    value=CircularBookState.speech_rate,
                    on_change=CircularBookState.change_speech_rate,
                    width="200px"
                ),
                rx.text(
                    rx.cond(
                        CircularBookState.current_speech_rate < 1.0,
                        "Slower",
                        rx.cond(
                            CircularBookState.current_speech_rate > 1.0,
                            "Faster",
                            "Normal"
                        )
                    ),
                    size="2",
                    color="var(--gray-9)",
                    width="80px"
                ),
                align="center",
                spacing="3",
                background="var(--gray-3)",
                padding="1em",
                border_radius="8px"
            ),
            padding_y="1em"
        )
    )


def toast_notification() -> rx.Component:
    return rx.cond(
        CircularBookState.show_toast,
        rx.box(
            rx.hstack(
                rx.text(CircularBookState.toast_message, color="white"),
                rx.button(
                    rx.icon("x"), 
                    on_click=CircularBookState.close_toast, 
                    size="1", 
                    variant="ghost",
                    color_scheme="gray",
                    _hover={"background": "rgba(255,255,255,0.2)"}
                ),
                align="center", 
                justify="between", 
                width="100%"
            ),
            position="fixed", 
            top="20px", 
            left="50%", 
            transform="translateX(-50%)",
            background="linear-gradient(135deg, var(--blue-9), var(--indigo-9))",
            color="white", 
            padding="1em", 
            border_radius="8px",
            box_shadow="0 4px 20px rgba(0,0,0,0.3)", 
            z_index="1000",
            min_width="300px", 
            max_width="500px"
        )
    )


def circular_book_page() -> rx.Component:
    return rx.container(
        rx.vstack(
            # Heading - shown on both mobile and desktop
            rx.heading(
                "The Sleeper in the Cave", 
                size="2", 
                text_align="center", 
                padding_bottom="1em",
                color="var(--accent-11)"
            ),
            
            # Desktop-only layout
            desktop_only(
                rx.vstack(
                    # Desktop-specific text
                    rx.text(
                        "The Sleeper By Alpha Hassan Kanu",
                        size="4",
                        color="var(--gray-11)",
                        text_align="center",
                        padding_bottom="1em"
                    ),
                    # Desktop navigation buttons below the text
                    desktop_navigation_buttons(),
                    align="center",
                    spacing="2",
                    width="100%"
                )
            ),
            
            # Mobile-only text
            mobile_only(
                rx.text(
                    "A narrated visual retelling of Al Khaf ", 
                    size="4", 
                    color="var(--gray-11)",
                    text_align="center", 
                    padding_bottom="2em"
                )
            ),
            
            # Book spread - shown on both mobile and desktop
            book_spread_component(),
            
            # Mobile controls (without navigation buttons)
            mobile_only(
                book_controls()
            ),
            
            # Spread indicator - shown on both
            spread_indicator(),
            
            # TTS Settings Panel - shown on both
            tts_settings_panel(),
            
            # Book cover credit
            rx.box(
                rx.text(
                    "",
                    size="1",
                    color="var(--gray-9)",
                    text_align="center",
                    font_style="italic"
                ),
                padding="0.5em",
                margin_top="0.5em"
            ),
            
            spacing="4", 
            align="center", 
            width="100%", 
            padding_y="2em",
        ),
        toast_notification(),
        
        # Initialize TTS with user interaction
        rx.script(
            """
            (function() {
                console.log("Initializing TTS system...");
                
                // Check browser compatibility
                const isFirefox = navigator.userAgent.toLowerCase().indexOf('firefox') > -1;
                const isChrome = /Chrome/.test(navigator.userAgent) && /Google Inc/.test(navigator.vendor);
                const isEdge = /Edg/.test(navigator.userAgent);
                
                console.log("Browser detected:", {
                    isFirefox: isFirefox,
                    isChrome: isChrome,
                    isEdge: isEdge
                });
                
                if ('speechSynthesis' in window) {
                    console.log("Web Speech API available");
                    
                    // Load voices when they become available
                    window.speechSynthesis.onvoiceschanged = function() {
                        const voices = window.speechSynthesis.getVoices();
                        console.log('Available TTS voices:', voices.length);
                        if (voices.length > 0) {
                            console.log('Sample voice:', voices[0].name, voices[0].lang);
                        }
                    };
                    
                    // Try to get voices immediately
                    const voices = window.speechSynthesis.getVoices();
                    if (voices.length === 0) {
                        console.log('Waiting for voices to load...');
                    } else {
                        console.log('Voices already loaded:', voices.length);
                    }
                } else {
                    console.log("Web Speech API not available - will use external TTS");
                }
                
                // For Firefox, pre-warm the audio system
                if (isFirefox) {
                    console.log("Firefox detected - audio system may need user interaction");
                    
                    // Create a silent audio to pre-warm the audio system
                    const silentAudio = new Audio();
                    silentAudio.src = "data:audio/wav;base64,UklGRigAAABXQVZFZm10IBIAAAABAAEARKwAAIhYAQACABAAZGF0YQQAAAAAAA==";
                    silentAudio.volume = 0;
                    
                    // Try to play on first user interaction
                    function warmAudio() {
                        silentAudio.play().catch(e => console.log("Audio warmup:", e));
                        document.removeEventListener('click', warmAudio);
                        document.removeEventListener('keydown', warmAudio);
                    }
                    
                    document.addEventListener('click', warmAudio);
                    document.addEventListener('keydown', warmAudio);
                }
            })();
            """
        ),
        
        style={
            "height": "100vh", 
            "background": "linear-gradient(135deg, #0f172a 0%, #1e293b 100%)", 
            "color": "white",
            "overflow": "auto"
        },
    )


# Add CSS animations for flipping and responsive styles
app = rx.App(
    style={
        # Flip animations
        "@keyframes flipForward": {
            "0%": {
                "transform": "rotateY(0deg)", 
                "transform-origin": "left center",
                "z-index": "1"
            },
            "50%": {
                "transform": "rotateY(-90deg)",
                "transform-origin": "left center",
                "z-index": "2"
            },
            "100%": {
                "transform": "rotateY(-180deg)",
                "transform-origin": "left center",
                "z-index": "2"
            }
        },
        
        "@keyframes flipBackward": {
            "0%": {
                "transform": "rotateY(0deg)",
                "transform-origin": "right center",
                "z-index": "1"
            },
            "50%": {
                "transform": "rotateY(90deg)",
                "transform-origin": "right center",
                "z-index": "2"
            },
            "100%": {
                "transform": "rotateY(180deg)",
                "transform-origin": "right center", 
                "z-index": "2"
            }
        },
        
        "@keyframes coverFlip": {
            "0%": {
                "transform": "rotateY(0deg) scale(1)",
                "opacity": "1"
            },
            "50%": {
                "transform": "rotateY(-180deg) scale(0.95)",
                "opacity": "0.7"
            },
            "100%": {
                "transform": "rotateY(-360deg) scale(1)",
                "opacity": "1"
            }
        },
        
        # Animation classes
        ".flipping-forward": {
            "animation": "flipForward 0.8s ease-in-out forwards",
            "box-shadow": "0 0 30px rgba(0,0,0,0.5)",
            "position": "relative"
        },
        
        ".flipping-backward": {
            "animation": "flipBackward 0.8s ease-in-out forwards",
            "box-shadow": "0 0 30px rgba(0,0,0,0.5)",
            "position": "relative"
        },
        
        ".flip-to-cover": {
            "animation": "coverFlip 1.5s ease-in-out forwards",
            "transform-style": "preserve-3d"
        },
        
        ".book-container": {
            "transform-style": "preserve-3d",
            "perspective": "1500px",
            "position": "relative"
        },
        
        ".page-left, .page-right": {
            "transform-style": "preserve-3d",
            "backface-visibility": "hidden"
        },
        
        # Ensure video pages maintain aspect ratio
        "video": {
            "object-fit": "fill"
        },
        
        # Cover page special effects
        ".cover-page": {
            "background-size": "cover",
            "background-position": "center",
            "position": "relative"
        },
        
        # Responsive styles
        "@media (max-width: 768px)": {
            ".book-container": {
                "transform": "scale(0.8)",
                "margin": "0 auto"
            },
            ".page-left, .page-right": {
                "height": "400px !important"
            }
        },
        
        "@media (max-width: 480px)": {
            ".book-container": {
                "transform": "scale(0.7)",
                "margin": "0 auto"
            },
            ".page-left, .page-right": {
                "height": "350px !important"
            }
        }
    }
)

app.add_page(circular_book_page, title="The Sleeper in the Cave - TTS Narration", route="/")