"""
Kanban board integration for task tracking.

This module integrates with Kanban board services (GitHub Projects, Trello, Jira)
to create and update tasks as they move through the workflow.
"""

import logging
from typing import Dict, Any, Optional, List
from enum import Enum

logger = logging.getLogger(__name__)


class KanbanService(Enum):
    """Supported Kanban services."""
    GITHUB_PROJECTS = "github"
    TRELLO = "trello"
    JIRA = "jira"
    CUSTOM = "custom"


class KanbanColumn(Enum):
    """Standard Kanban columns."""
    BACKLOG = "backlog"
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    REVIEW = "review"
    DONE = "done"


class KanbanCard:
    """Represents a card/ticket in a Kanban board."""
    
    def __init__(self, title: str, description: str = "", 
                 assignee: Optional[str] = None, labels: List[str] = None):
        self.title = title
        self.description = description
        self.assignee = assignee
        self.labels = labels or []
        self.column = KanbanColumn.BACKLOG
        self.external_id: Optional[str] = None
        self.url: Optional[str] = None
        self.metadata: Dict[str, Any] = {}
        
    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary."""
        return {
            "title": self.title,
            "description": self.description,
            "assignee": self.assignee,
            "labels": self.labels,
            "column": self.column.value,
            "external_id": self.external_id,
            "url": self.url,
            "metadata": self.metadata
        }


class KanbanIntegration:
    """Base class for Kanban service integrations."""
    
    def __init__(self, service: KanbanService, config: Dict[str, Any]):
        self.service = service
        self.config = config
        self.authenticated = False
        
    async def authenticate(self) -> bool:
        """Authenticate with the Kanban service."""
        raise NotImplementedError
        
    async def create_card(self, card: KanbanCard, 
                         board_id: str) -> Optional[KanbanCard]:
        """Create a new card on the board."""
        raise NotImplementedError
        
    async def update_card(self, card_id: str, 
                         updates: Dict[str, Any]) -> bool:
        """Update an existing card."""
        raise NotImplementedError
        
    async def move_card(self, card_id: str, 
                       column: KanbanColumn) -> bool:
        """Move a card to a different column."""
        raise NotImplementedError
        
    async def get_card(self, card_id: str) -> Optional[KanbanCard]:
        """Get a card by ID."""
        raise NotImplementedError
        
    async def search_cards(self, query: str, 
                          board_id: Optional[str] = None) -> List[KanbanCard]:
        """Search for cards matching query."""
        raise NotImplementedError


class MockKanbanIntegration(KanbanIntegration):
    """Mock Kanban integration for testing."""
    
    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(KanbanService.CUSTOM, config or {})
        self.cards: Dict[str, KanbanCard] = {}
        self.next_id = 1
        
    async def authenticate(self) -> bool:
        """Mock authentication always succeeds."""
        self.authenticated = True
        logger.info("Mock Kanban integration authenticated")
        return True
        
    async def create_card(self, card: KanbanCard, 
                         board_id: str) -> Optional[KanbanCard]:
        """Create a mock card."""
        if not self.authenticated:
            await self.authenticate()
            
        # Generate ID
        card_id = f"MOCK-{self.next_id}"
        self.next_id += 1
        
        # Set card properties
        card.external_id = card_id
        card.url = f"https://mock-kanban.example.com/cards/{card_id}"
        card.metadata = {
            "created_at": "2024-01-15T10:30:00Z",
            "board_id": board_id,
            "service": "mock"
        }
        
        # Store card
        self.cards[card_id] = card
        
        logger.info(f"Created mock card: {card_id} - {card.title}")
        return card
        
    async def update_card(self, card_id: str, 
                         updates: Dict[str, Any]) -> bool:
        """Update a mock card."""
        if card_id not in self.cards:
            logger.warning(f"Card not found: {card_id}")
            return False
            
        card = self.cards[card_id]
        
        # Apply updates
        if "title" in updates:
            card.title = updates["title"]
        if "description" in updates:
            card.description = updates["description"]
        if "assignee" in updates:
            card.assignee = updates["assignee"]
        if "labels" in updates:
            card.labels = updates["labels"]
        if "column" in updates:
            try:
                card.column = KanbanColumn(updates["column"])
            except ValueError:
                logger.warning(f"Invalid column: {updates['column']}")
                
        logger.info(f"Updated mock card: {card_id}")
        return True
        
    async def move_card(self, card_id: str, 
                       column: KanbanColumn) -> bool:
        """Move a mock card to a different column."""
        if card_id not in self.cards:
            return False
            
        self.cards[card_id].column = column
        logger.info(f"Moved card {card_id} to {column.value}")
        return True
        
    async def get_card(self, card_id: str) -> Optional[KanbanCard]:
        """Get a mock card by ID."""
        return self.cards.get(card_id)
        
    async def search_cards(self, query: str, 
                          board_id: Optional[str] = None) -> List[KanbanCard]:
        """Search mock cards."""
        results = []
        for card in self.cards.values():
            if (query.lower() in card.title.lower() or 
                query.lower() in card.description.lower()):
                if board_id is None or card.metadata.get("board_id") == board_id:
                    results.append(card)
                    
        return results


class KanbanManager:
    """High-level manager for Kanban operations."""
    
    def __init__(self, integration: KanbanIntegration):
        self.integration = integration
        self.default_board_id: Optional[str] = None
        
    async def initialize(self, default_board_id: Optional[str] = None) -> bool:
        """Initialize the Kanban manager."""
        self.default_board_id = default_board_id
        return await self.integration.authenticate()
        
    async def create_task_card(self, task: Dict[str, Any], 
                              board_id: Optional[str] = None) -> Optional[KanbanCard]:
        """Create a Kanban card from a task."""
        board_id = board_id or self.default_board_id
        if not board_id:
            logger.error("No board ID specified")
            return None
            
        # Extract task information
        title = task.get("title", "Untitled Task")
        description = task.get("description", "")
        
        # Determine assignee from agent assignment
        assignee = None
        if task.get("assigned_agent"):
            assignee = f"agent:{task['assigned_agent']}"
            
        # Determine labels
        labels = []
        if task.get("priority"):
            labels.append(f"priority:{task['priority']}")
        if task.get("type"):
            labels.append(f"type:{task['type']}")
            
        # Create card
        card = KanbanCard(
            title=title,
            description=description,
            assignee=assignee,
            labels=labels
        )
        
        # Set initial column based on task status
        status = task.get("status", "backlog")
        if status == "assigned" or status == "in_progress":
            card.column = KanbanColumn.IN_PROGRESS
        elif status == "review":
            card.column = KanbanColumn.REVIEW
        elif status == "completed":
            card.column = KanbanColumn.DONE
        else:
            card.column = KanbanColumn.TODO
            
        # Create card in Kanban service
        created_card = await self.integration.create_card(card, board_id)
        
        if created_card:
            logger.info(f"Created Kanban card for task: {task.get('id', 'unknown')}")
            
        return created_card
        
    async def update_task_status(self, task_id: str, status: str, 
                                kanban_card_id: Optional[str] = None) -> bool:
        """Update Kanban card status based on task status."""
        if not kanban_card_id:
            # In production, we'd look up the card ID from task metadata
            logger.warning(f"No Kanban card ID for task {task_id}")
            return False
            
        # Map task status to Kanban column
        column_map = {
            "backlog": KanbanColumn.BACKLOG,
            "todo": KanbanColumn.TODO,
            "assigned": KanbanColumn.TODO,
            "in_progress": KanbanColumn.IN_PROGRESS,
            "review": KanbanColumn.REVIEW,
            "completed": KanbanColumn.DONE,
            "done": KanbanColumn.DONE
        }
        
        column = column_map.get(status.lower())
        if not column:
            logger.warning(f"Unknown status for Kanban mapping: {status}")
            return False
            
        # Move card
        return await self.integration.move_card(kanban_card_id, column)
        
    async def sync_task_updates(self, task: Dict[str, Any], 
                               kanban_card_id: Optional[str] = None) -> bool:
        """Sync task updates to Kanban card."""
        if not kanban_card_id:
            return False
            
        updates = {}
        
        # Update title if changed
        if task.get("title"):
            updates["title"] = task["title"]
            
        # Update description if changed
        if task.get("description"):
            updates["description"] = task["description"]
            
        # Update assignee if changed
        if task.get("assigned_agent"):
            updates["assignee"] = f"agent:{task['assigned_agent']}"
            
        # Update labels
        labels = []
        if task.get("priority"):
            labels.append(f"priority:{task['priority']}")
        if task.get("type"):
            labels.append(f"type:{task['type']}")
        if labels:
            updates["labels"] = labels
            
        if updates:
            return await self.integration.update_card(kanban_card_id, updates)
            
        return True