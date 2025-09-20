"""
Basic usage example for UoZo Living AI System

This example demonstrates the core functionality of the UoZo system,
including intent processing, stabilization, and response generation.
"""

import asyncio
import sys
import os

# Add the parent directory to the path so we can import uozo
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from uozo import LivingAI, CharacterZo


async def basic_example():
    """Basic example showing intent processing and response generation"""
    print("🤖 UoZo Living AI System - Basic Usage Example")
    print("=" * 50)
    
    # Create AI instance with default character (โซ)
    zo_ai = LivingAI()
    
    print(f"✅ Initialized {zo_ai.identity.get_identity()}")
    print(f"📊 Stabilization threshold: {zo_ai.intent_processor.config.intent.stabilization_threshold}")
    print()
    
    # Send multiple intents to the AI
    intents = [
        "อยากสร้างอะไรไหม",
        "สร้างเอไอแบบมีชีวิต", 
        "ขั้นตอนทางเทคนิค ทำยังไง"
    ]
    
    print("📝 Sending intents to AI:")
    for i, intent_text in enumerate(intents, 1):
        print(f"  {i}. {intent_text}")
        response = await zo_ai.receive_intent(intent_text)
        print(f"     → {response}")
        print()
    
    # Check stabilization
    print("🔄 Checking intent stabilization...")
    is_ready = await zo_ai.stabilize()
    
    if is_ready:
        print("✅ Intents have stabilized! Ready to emit response.")
        print()
        
        # Generate final response
        print("💫 Emitting existence...")
        final_response = await zo_ai.emit_existence()
        print(f"🎯 Final Response: {final_response}")
    else:
        print("⏳ Intents not yet stabilized. Need more intents.")
    
    print()
    print("📊 System Status:")
    status = zo_ai.get_status()
    for key, value in status.items():
        print(f"  {key}: {value}")


async def emotional_example():
    """Example showing emotional processing and empathy"""
    print("\n" + "=" * 50)
    print("💝 Emotional Processing Example")
    print("=" * 50)
    
    zo_ai = LivingAI()
    
    # Send emotional intents
    emotional_intents = [
        "ผมรู้สึกเศร้ามาก",
        "ทำอะไรไม่ถูกเลย",
        "ช่วยผมหน่อยได้ไหม"
    ]
    
    print("💔 Sending emotional intents:")
    for intent_text in emotional_intents:
        print(f"  User: {intent_text}")
        response = await zo_ai.receive_intent(intent_text)
        print(f"  Zo: {response}")
        print()
    
    # Check stabilization and emit response
    is_ready = await zo_ai.stabilize()
    if is_ready:
        final_response = await zo_ai.emit_existence()
        print(f"💝 Empathetic Response: {final_response}")


async def memory_example():
    """Example showing memory search functionality"""
    print("\n" + "=" * 50)
    print("🧠 Memory System Example")
    print("=" * 50)
    
    zo_ai = LivingAI()
    
    # First, create some memories by having conversations
    conversations = [
        ["สวัสดีครับ โซ", "ผมชื่อ Alex", "ผมเป็นนักพัฒนา"],
        ["วันนี้อากาศดีจัง", "อยากไปเดินเล่น", "ที่สวนสาธารณะ"],
        ["ผมกำลังเรียน AI", "อยากสร้างระบบ chatbot", "ที่ฉลาดและเข้าใจคน"]
    ]
    
    print("💭 Creating memories through conversations...")
    for i, conversation in enumerate(conversations, 1):
        print(f"\n🗣️ Conversation {i}:")
        for intent_text in conversation:
            await zo_ai.receive_intent(intent_text)
        
        is_ready = await zo_ai.stabilize()
        if is_ready:
            response = await zo_ai.emit_existence()
            print(f"  Final response: {response}")
    
    # Search memory
    print("\n🔍 Searching memory:")
    search_queries = ["สร้าง", "AI", "สวัสดี"]
    
    for query in search_queries:
        print(f"\n  Query: '{query}'")
        results = zo_ai.search_memory(query, limit=3)
        if results:
            for result in results:
                print(f"    - {result['intent_text']} → {result['response_text'][:50]}...")
        else:
            print("    No results found")


async def character_customization_example():
    """Example showing character customization"""
    print("\n" + "=" * 50)
    print("🎭 Character Customization Example")
    print("=" * 50)
    
    # Create custom character
    custom_character = CharacterZo()
    
    # Show character information
    print("📋 Character Information:")
    print(f"  Name: {custom_character.profile.name}")
    print(f"  Role: {custom_character.profile.role}")
    print(f"  Personality: {custom_character.get_personality_description()}")
    print(f"  Speaking Style: {custom_character.profile.speaking_style}")
    print()
    
    # Show response patterns
    print("💬 Response Patterns:")
    patterns = ["greeting", "listening", "understanding"]
    for pattern in patterns:
        response = custom_character.get_response_pattern(pattern)
        print(f"  {pattern}: {response}")
    print()
    
    # Show emotional states
    print("😊 Emotional States:")
    emotions = ["compassion", "wisdom", "patience", "understanding"]
    for emotion in emotions:
        level = custom_character.get_emotional_state(emotion)
        print(f"  {emotion}: {level:.2f}")
    print()
    
    # Show character prompt for LLM
    print("🤖 Character Prompt for LLM:")
    prompt = custom_character.get_character_prompt()
    print(prompt[:200] + "..." if len(prompt) > 200 else prompt)


async def main():
    """Run all examples"""
    try:
        await basic_example()
        await emotional_example()
        await memory_example()
        await character_customization_example()
        
        print("\n" + "=" * 50)
        print("✅ All examples completed successfully!")
        print("🌟 UoZo Living AI System is ready for use!")
        print("=" * 50)
        
    except Exception as e:
        print(f"❌ Error running examples: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    # Run the examples
    asyncio.run(main())
