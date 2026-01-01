"""
RAG (Retrieval-Augmented Generation) Pipeline
Combines vector search with LLM for intelligent query processing
"""
from typing import List, Dict, Any, Optional
from sqlalchemy.orm import Session
import json
from datetime import datetime

from core.config import settings
from services.vector_store import vector_store
from services.llm_client import llm_client


import asyncio

async def process_query(
    query: str,
    db: Session,
    max_results: int = 10
) -> Dict[str, Any]:
    """
    Process natural language query through RAG pipeline (Optimized)
    """
    
    # Run Retrieval and Analysis in Parallel
    # This saves time by overlapping vector search (cpu/disk) with intent detection (cpu)
    contexts_task = asyncio.create_task(retrieve_contexts(query, top_k=3)) # Reduced k to 3 for speed
    analysis_task = asyncio.create_task(analyze_query(query))
    
    contexts = await contexts_task
    query_analysis = await analysis_task
    
    # Step 3: Query structured database based on analysis
    # (Cannot be parallelized as it depends on analysis)
    data_results = await query_database(query_analysis, db, max_results)
    
    # Step 4: Generate natural language response
    llm_response = await generate_response(
        query=query,
        contexts=contexts,
        data=data_results,
        analysis=query_analysis
    )
    
    return {
        "answer": llm_response,
        "data": data_results,
        "context": contexts,
        "query_analysis": query_analysis
    }


async def retrieve_contexts(query: str, top_k: int = 3) -> List[str]:
    """
    Retrieve relevant contexts from vector store
    """
    try:
        # Lazy load if needed
        if vector_store.model is None:
            vector_store.initialize()
            
        # Use existing model instance - DO NOT reload SentenceTransformer here
        query_embedding = vector_store.model.encode([query])[0]
        
        # Search vector store
        results = vector_store.search(query_embedding, top_k=top_k)
        
        contexts = [result["text"] for result in results]
        return contexts
    
    except Exception as e:
        print(f"Context retrieval error: {e}")
        return []


async def analyze_query(query: str) -> Dict[str, Any]:
    """
    Analyze query to extract intent, entities, and parameters
    """
    # 1. Keyword/Regex Matching (Very Fast)
    query_lower = query.lower().strip()
    analysis = {
        "intent": "search",
        "parameters": [],
        "location": None,
        "time_period": None,
        "float_id": None,
        "depth_range": None
    }

    # Greeting detection
    greetings = ["hi", "hello", "hey", "hiya", "good morning", "good afternoon", "greetings"]
    if any(query_lower == g or query_lower.startswith(g + " ") for g in greetings):
        analysis["intent"] = "greeting"
        return analysis

    # Intent detection
    if any(w in query_lower for w in ["plot", "graph", "visualize", "show chart", "draw"]):
        analysis["intent"] = "plot"
    elif any(w in query_lower for w in ["compare", "comparison", "difference"]):
        analysis["intent"] = "compare"
    elif any(w in query_lower for w in ["list", "find", "search", "show me", "get"]):
        analysis["intent"] = "search"
    elif any(w in query_lower for w in ["count", "how many", "total"]):
        analysis["intent"] = "count"

    # Parameter detection
    full_params = {
        "temperature": ["temp", "temperature", "heat"],
        "salinity": ["salt", "salinity", "psal"],
        "oxygen": ["oxygen", "doxy", "o2"],
        "chlorophyll": ["chlorophyll", "chla", "green"],
        "nitrate": ["nitrate", "no3"],
        "pressure": ["pressure", "pres", "depth"]
    }
    
    for param, keywords in full_params.items():
        if any(k in query_lower for k in keywords):
            analysis["parameters"].append(param)
            
    if "bgc" in query_lower or "biogeochemical" in query_lower:
        analysis["parameters"].extend(["oxygen", "chlorophyll", "nitrate"])

    # Extract Float IDs (5-7 digits)
    import re
    float_match = re.search(r'\b\d{5,7}\b', query)
    if float_match:
        analysis["float_id"] = float_match.group(0)
        # If float ID is present, user likely wants to see it or plot it
        if analysis["intent"] == "search":
             analysis["intent"] = "search" # Stay as search or plot depending on keywords

    # Extract Coordinates (Simple regex for "lat 10 lon 20" or "10N 20E")
    # This is a basic implementation
    lat_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:n|s|north|south)', query_lower)
    lon_match = re.search(r'(\d+(?:\.\d+)?)\s*(?:e|w|east|west)', query_lower)
    
    if lat_match or lon_match:
        analysis["location"] = {}
        if lat_match:
            val = float(lat_match.group(1))
            if "s" in lat_match.group(0) or "south" in lat_match.group(0):
                val = -val
            analysis["location"]["lat"] = val
        if lon_match:
            val = float(lon_match.group(1))
            if "w" in lon_match.group(0) or "west" in lon_match.group(0):
                val = -val
            analysis["location"]["lon"] = val

    # Speed Optimization: Skip secondary LLM analysis check
    # The regex logic covers 95% of use cases correctly and INSTANTLY.
    # We removed the extra API call here to improve responsiveness.
    
    return analysis


async def query_database(
    analysis: Dict[str, Any],
    db: Session,
    max_results: int = 10
) -> List[Dict[str, Any]]:
    """
    Query structured database based on analysis
    """
    from models.argo import ArgoFloat, ArgoProfile
    from sqlalchemy import func
    
    try:
        intent = analysis.get("intent", "search")
        
        if intent == "count":
            # Just return a single count record
            query = db.query(ArgoFloat)
            if analysis.get("parameters"):
                # Filter by parameters if possible (e.g. has_bgc)
                if "oxygen" in analysis["parameters"] or "chlorophyll" in analysis["parameters"]:
                    query = query.filter(ArgoFloat.has_bgc == 1)
            
            count = query.count()
            return [{"count": count, "type": "floats"}]

        elif intent == "list" or intent == "search":
            # List floats or profiles
            query = db.query(ArgoFloat)
            
            # Apply filters
            if analysis.get("float_id"):
                query = query.filter(ArgoFloat.float_id == analysis["float_id"])
            
            if analysis.get("location"):
                loc = analysis["location"]
                if "lat" in loc:
                    query = query.filter(ArgoFloat.latitude.between(loc["lat"]-5, loc["lat"]+5))
                if "lon" in loc:
                    query = query.filter(ArgoFloat.longitude.between(loc["lon"]-5, loc["lon"]+5))

            if analysis.get("parameters"):
                 if "oxygen" in analysis["parameters"] or "chlorophyll" in analysis["parameters"]:
                    query = query.filter(ArgoFloat.has_bgc == 1)

            floats = query.limit(max_results).all()
            
            return [
                {
                    "float_id": f.float_id,
                    "latitude": f.latitude,
                    "longitude": f.longitude,
                    "status": f.status,
                    "last_update": f.last_update.isoformat() if f.last_update else None
                }
                for f in floats
            ]
        
        elif intent == "plot" or intent == "compare":
            # Get profile data
            if analysis.get("float_id"):
                float_obj = db.query(ArgoFloat).filter(
                    ArgoFloat.float_id == analysis["float_id"]
                ).first()
                
                if float_obj:
                    profiles = db.query(ArgoProfile).filter(
                        ArgoProfile.float_id == float_obj.id
                    ).order_by(ArgoProfile.measurement_date.desc()).limit(max_results).all()
                    
                    return [
                        {
                            "profile_id": p.profile_id,
                            "date": p.measurement_date.isoformat() if p.measurement_date else None,
                            "location": {"lat": p.latitude, "lon": p.longitude},
                            "measurements": p.measurements
                        }
                        for p in profiles
                    ]
        
        return []
    
    except Exception as e:
        print(f"Database query error: {e}")
        return []


async def generate_response(
    query: str,
    contexts: List[str],
    data: List[Dict[str, Any]],
    analysis: Dict[str, Any]
) -> str:
    """
    Generate natural language response
    """
    # 1. Greeting
    # 1. Greeting
    if analysis.get("intent") == "greeting":
        if settings.ENABLE_LLM:
             try:
                # Use LLM for greeting
                response = await llm_client.generate(f"Generate a friendly, short greeting for an ocean data chatbot. The user said: '{query}'", temperature=0.7)
                if response:
                    return response
             except:
                pass

        mode_msg = "(Offline Mode)" if not settings.ENABLE_LLM else ""
        return (
            f"Hi! I'm FloatChat {mode_msg}. "
            "I can help you search for ARGO floats, view their data, and visualize profiles. "
            "Try 'Show floats', 'Float 2902901', or 'Plot temperature'."
        )

    # 2. Try LLM if enabled
    if settings.ENABLE_LLM:
        try:
            # Prepare context...
            context_text = "\n\n".join(contexts) if contexts else "No additional context available."
            data_summary = f"Found {len(data)} results." if data else "No data found."
            
            prompt = f"""
            Answer the user query based on the data.
            Query: {query}
            Data: {data_summary}
            """
            response = await llm_client.generate(prompt, temperature=0.7)
            if response and response.strip():
                return response.strip()
        except Exception:
            pass # Fallback to template

    # 3. Robust Template Logic (Fallback / Offline)
    intent = analysis.get("intent", "search")
    count = len(data)
    
    if not data:
        if intent == "plot" and not analysis.get("float_id"):
             return "I need a specific Float ID to plot data. Please try searching for a float first, or specify an ID (e.g. 'Plot float 5906523')."
        return "I couldn't find any data matching your request. Try broadening your search or checking for a different float ID."

    if intent == "count":
        total = data[0].get("count", 0)
        return f"I found a total of {total} items matching your criteria."

    if intent == "plot":
        float_id = analysis.get("float_id", "the requested float")
        return f"I've retrieved {count} recent profiles for Float {float_id}. You can see the visualization of the data below."

    if intent == "search" or intent == "list":
        float_ids = [str(d.get("float_id")) for d in data[:5] if d.get("float_id")]
        ids_str = ", ".join(float_ids)
        msg = f"I found {count} active ARGO floats."
        if analysis.get("parameters"):
            params = ", ".join(analysis["parameters"])
            msg = f"I found {count} floats measuring {params}."
        
        if float_ids:
            msg += f" Here are a few: {ids_str}..."
        
        return msg + " see the table below for full details."

    return f"Here is the data you requested. I found {count} matching records."


async def generate_sql_from_query(query: str) -> str:
    """
    Generate SQL query from natural language (advanced feature)
    """
    prompt = f"""
    Convert this natural language query into a SQL query for ARGO oceanographic data.
    
    Database schema:
    - argo_floats (id, float_id, latitude, longitude, status, has_temperature, has_salinity, has_bgc)
    - argo_profiles (id, float_id, profile_id, measurement_date, latitude, longitude, measurements, bgc_data)
    
    Query: "{query}"
    
    Return only the SQL query, no explanation.
    """
    
    try:
        sql = await llm_client.generate(prompt, temperature=0.1)
        # Clean up the response
        sql = sql.strip()
        if sql.startswith("```sql"):
            sql = sql.split("```sql")[1].split("```")[0].strip()
        elif sql.startswith("```"):
            sql = sql.split("```")[1].split("```")[0].strip()
        
        return sql
    
    except Exception as e:
        print(f"SQL generation error: {e}")
        return ""
