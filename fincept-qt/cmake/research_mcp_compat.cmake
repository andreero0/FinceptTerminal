# research_mcp_compat.cmake — research build only (daily/research-*).
# Restores the named read-only MCP tools Ero's clients call on top of 4.5.3's
# core tools. See src/mcp/compat/LegacyToolCompat.h. Kept out of the main
# source lists so upstream merges touch one include line.
option(FINCEPT_RESEARCH_MCP_COMPAT "Register the restored named research MCP tools" ON)
if(FINCEPT_RESEARCH_MCP_COMPAT)
    set(FINCEPT_RESEARCH_MCP_COMPAT_SOURCES
        src/mcp/compat/LegacyToolCompat.cpp
        src/mcp/compat/LegacyToolShape.cpp
        src/mcp/compat/legacy/MarketsTools.cpp
        src/mcp/compat/legacy/EdgarTools.cpp
        src/mcp/compat/legacy/NewsTools.cpp
        src/mcp/compat/legacy/EquityResearchTools.cpp
        src/mcp/compat/legacy/GovDataTools.cpp
    )
    list(APPEND MCP_SOURCES ${FINCEPT_RESEARCH_MCP_COMPAT_SOURCES})
    # Each legacy file defines TAG / helpers at namespace scope: one TU each.
    set_source_files_properties(${FINCEPT_RESEARCH_MCP_COMPAT_SOURCES}
        PROPERTIES SKIP_UNITY_BUILD_INCLUSION TRUE)
    add_compile_definitions(FINCEPT_RESEARCH_MCP_COMPAT=1)
endif()
