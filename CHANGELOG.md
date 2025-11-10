# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

#### Advanced Features
- **Milestones**: Zero-duration markers for phase gates and decision points
  - `is_milestone` flag with optional `milestone_type` classification
  - Full integration with critical path analysis
  
- **Advanced Dependencies**: All 4 PDM relationship types
  - Finish-to-Start (FS) - Classic sequential dependencies
  - Start-to-Start (SS) - Parallel work with offset
  - Finish-to-Finish (FF) - Synchronized completion
  - Start-to-Finish (SF) - Just-in-time delivery
  - Positive lags (delays) and negative lags (leads/fast-tracking)

- **Activity Constraints**: 6 constraint types for date-driven scheduling
  - SNET (Start No Earlier Than) - Permits, resource availability
  - SLAT (Start No Later Than) - Weather windows, deadlines
  - FNET (Finish No Earlier Than) - Inspections, approvals
  - FLAT (Finish No Later Than) - Milestone deadlines
  - MSO (Must Start On) - Hard start date constraints
  - MFO (Must Finish On) - Hard finish date constraints

- **Baseline Management**: Schedule snapshots and variance tracking
  - Immutable baseline snapshots with timestamps
  - Duration, start, and finish variance calculation
  - Comparison against original plan
  - Multiple baseline support

- **WBS Hierarchy**: Work Breakdown Structure with multi-level organization
  - Hierarchical WBS codes (1, 1.1, 1.1.1, etc.)
  - Parent-child relationships
  - Summary tasks with automatic duration rollup
  - WBS tree generation and queries

- **Production Features**:
  - Parallel Monte Carlo simulation using `ProcessPoolExecutor`
  - Advanced analytics (sensitivity, criticality, significance indices)
  - JSON serialization with versioning
  - Type-safe immutable data models
  - Comprehensive error handling and validation

### Documentation
- 7 focused example scripts demonstrating each feature
- Complete integration example
- Comprehensive README with quick start guides
- API documentation in docstrings

### Testing
- 68 comprehensive unit and integration tests
- Full coverage of all Tier 1 features
- Backward compatibility tests
- Reorganized test structure for maintainability

### Changed
- Upgraded algorithm complexity analysis - confirmed O(V+E) optimal
- Improved serialization format for better structure
- Enhanced CPM engine to support all dependency and constraint types
- Reorganized test files for better organization

### Fixed
- Test compatibility issues with new features
- Serialization format consistency

## [0.1.0] - 2024-08-09 (Current Release)

### Added
- Initial release with core Schedule Risk Analysis functionality
- Basic Monte Carlo simulation
- Three-point estimation support
- Risk register with probability and impact
- Critical Path Method (CPM) calculation
- Sensitivity, criticality, and significance analysis
- Visualization support (histograms, S-curves, tornado charts)
- CLI interface
- Working days calendar with holiday support

[Unreleased]: https://github.com/jaikumarpr/rhizk/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/jaikumarpr/rhizk/releases/tag/v0.1.0

