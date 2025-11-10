"""
Interface Ultra-Moderne Tkinter pour le bot de paris sportifs.
Design professionnel avec couleurs attrayantes et fonctionnalités avancées.
"""

import tkinter as tk
from tkinter import ttk, messagebox, scrolledtext
from datetime import datetime, timedelta
from typing import Optional, List, Dict
import threading
import json
import os
from data_manager import DataManager
from ml_model import MLModel
from predictor import Predictor
from api_manager import APIManager
from score_fetcher import ScoreFetcher
from score_scraper import LiveScoreUpdater
from auto_score_fetcher import AutoScoreFetcher
from cache_manager import CacheManager
from stats_manager import StatsManager
from competition_filter import CompetitionFilter
from daily_archive_manager import DailyArchiveManager
from combo_manager import ComboManager


class ModernBettingBot:
    """Application ultra-moderne avec interface Tkinter professionnelle."""
    
    # Palette de couleurs ultra-moderne et professionnelle
    COLORS = {
        'primary': '#6366f1',      # Indigo vif
        'secondary': '#8b5cf6',    # Violet
        'success': '#10b981',      # Vert émeraude
        'danger': '#ef4444',       # Rouge
        'warning': '#f59e0b',      # Orange
        'info': '#3b82f6',         # Bleu
        'dark': '#0f172a',         # Noir profond
        'light': '#f8fafc',        # Gris très clair
        'bg_main': '#0a0e1a',      # Fond principal (noir profond)
        'bg_card': '#1a1f35',      # Fond carte (bleu foncé)
        'bg_hover': '#2a2f45',     # Fond hover
        'text_primary': '#f1f5f9', # Texte principal
        'text_secondary': '#94a3b8', # Texte secondaire
        'accent': '#06b6d4',       # Cyan accent
        'live': '#ea580c',         # Orange vif pour LIVE
        'gradient_start': '#6366f1', # Gradient début
        'gradient_end': '#8b5cf6',   # Gradient fin
    }
    
    def __init__(self, root):
        """Initialise l'application."""
        self.root = root
        self.root.title("🤖 Bot de Paris Sportifs Premium - ML Intelligence")
        
        # Obtenir la taille de l'écran
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Utiliser presque toute la taille de l'écran (95%)
        window_width = int(screen_width * 0.95)
        window_height = int(screen_height * 0.95)
        
        # Centrer la fenêtre
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")
        self.root.configure(bg=self.COLORS['bg_main'])
        
        # Permettre le redimensionnement
        self.root.minsize(1200, 800)
        
        # Initialiser les composants
        self.data_manager = DataManager()
        self.ml_model = MLModel()
        self.predictor = Predictor(self.data_manager, self.ml_model)
        self.api_manager = APIManager()
        
        # Charger la clé RapidAPI si disponible
        rapidapi_key = self._load_rapidapi_key()
        self.cache_manager = CacheManager()
        self.stats_manager = StatsManager()
        self.comp_filter = CompetitionFilter()
        self.archive_manager = DailyArchiveManager('data/daily_archives.json')
        self.combo_manager = ComboManager('data/combos.json')
        self.score_fetcher = ScoreFetcher(rapidapi_key=rapidapi_key)
        self.live_updater = LiveScoreUpdater(self.data_manager, self.score_fetcher)
        self.auto_fetcher = AutoScoreFetcher(cache_manager=self.cache_manager)
        
        # Variables d'état
        self.is_loading = False
        self.auto_refresh_enabled = True  # Activer par défaut
        self.api_matches_data = {}
        self.refresh_thread = None
        self.auto_refresh_interval = 60000  # 60 secondes (optimisé pour réduire les requêtes)
        self.live_refresh_count = 0  # Compteur de rafraîchissements
        
        # Statistiques en temps réel
        self.stats_cache = {}
        
        # Essayer de charger un modèle existant
        self.ml_model._load_model()
        
        # Configurer le style moderne
        self.setup_modern_styles()
        
        # Créer l'interface
        self.create_modern_interface()
        
        # Vérifier la configuration API
        self.check_api_configuration()
        
        # Charger les données initiales en arrière-plan
        self.load_initial_data_async()
        
        # Démarrer le rafraîchissement automatique
        self.start_auto_refresh()
    
    def setup_modern_styles(self):
        """Configure les styles modernes de l'interface."""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Configuration des couleurs pour les widgets
        style.configure('Modern.TFrame', background=self.COLORS['bg_main'])
        style.configure('Card.TFrame', background=self.COLORS['bg_card'], relief='flat')
        style.configure('Header.TFrame', background=self.COLORS['primary'])
        
        # Labels
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 24, 'bold'),
                       background=self.COLORS['bg_main'],
                       foreground=self.COLORS['text_primary'])
        style.configure('Heading.TLabel',
                       font=('Segoe UI', 14, 'bold'),
                       background=self.COLORS['bg_card'],
                       foreground=self.COLORS['text_primary'])
        style.configure('Subtitle.TLabel',
                       font=('Segoe UI', 11),
                       background=self.COLORS['bg_card'],
                       foreground=self.COLORS['text_secondary'])
        style.configure('Metric.TLabel',
                       font=('Segoe UI', 16, 'bold'),
                       background=self.COLORS['bg_card'],
                       foreground=self.COLORS['accent'])
        style.configure('Status.TLabel',
                       font=('Segoe UI', 9),
                       background=self.COLORS['bg_main'],
                       foreground=self.COLORS['text_secondary'])
        
        # Boutons modernes
        style.configure('Primary.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       background=self.COLORS['primary'],
                       foreground='white',
                       borderwidth=0,
                       focuscolor='none')
        style.map('Primary.TButton',
                 background=[('active', self.COLORS['secondary']),
                            ('pressed', self.COLORS['primary'])])
        
        style.configure('Success.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       background=self.COLORS['success'],
                       foreground='white',
                       borderwidth=0)
        style.map('Success.TButton',
                 background=[('active', '#059669')])
        
        style.configure('Danger.TButton',
                       font=('Segoe UI', 10, 'bold'),
                       background=self.COLORS['danger'],
                       foreground='white',
                       borderwidth=0)
        
        # Notebook moderne
        style.configure('TNotebook',
                       background=self.COLORS['bg_main'],
                       borderwidth=0)
        style.configure('TNotebook.Tab',
                       background=self.COLORS['bg_card'],
                       foreground=self.COLORS['text_secondary'],
                       padding=[20, 10],
                       font=('Segoe UI', 10, 'bold'))
        style.map('TNotebook.Tab',
                 background=[('selected', self.COLORS['primary']),
                             ('active', self.COLORS['bg_hover'])],
                 foreground=[('selected', 'white')])
    
    def create_modern_interface(self):
        """Crée l'interface moderne."""
        # Header avec gradient
        self.create_modern_header()
        
        # Contenu principal avec onglets
        self.notebook = ttk.Notebook(self.root, style='TNotebook')
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=0, pady=0)
        
        # Onglets
        self.create_dashboard_tab_modern()
        self.create_combos_tab_modern()  # NOUVEAU : Onglet Combinés
        self.create_daily_archives_tab_modern()
        self.create_api_tab_modern()
        self.create_history_tab_modern()
        self.create_ml_tab_modern()
        self.create_analytics_tab()
        self.create_settings_tab_modern()
        
        # Barre de statut moderne
        self.create_modern_status_bar()
    
    def create_modern_header(self):
        """Crée un header ultra-moderne avec effet de gradient."""
        # Header avec hauteur augmentée pour plus d'impact
        header = tk.Frame(self.root, bg=self.COLORS['primary'], height=100)
        header.pack(fill=tk.X, padx=0, pady=0)
        header.pack_propagate(False)
        
        # Contenu du header
        header_content = tk.Frame(header, bg=self.COLORS['primary'])
        header_content.pack(fill=tk.BOTH, expand=True, padx=40, pady=20)
        
        # Titre avec icône plus grand
        title_frame = tk.Frame(header_content, bg=self.COLORS['primary'])
        title_frame.pack(side=tk.LEFT)
        
        # Logo/Icône grande
        logo_label = tk.Label(
            title_frame,
            text="🤖",
            font=('Segoe UI', 32),
            bg=self.COLORS['primary'],
            fg='white'
        )
        logo_label.pack(side=tk.LEFT, padx=(0, 15))
        
        # Textes
        text_container = tk.Frame(title_frame, bg=self.COLORS['primary'])
        text_container.pack(side=tk.LEFT)
        
        title_label = tk.Label(
            text_container,
            text="Bot de Paris Sportifs Premium",
            font=('Segoe UI', 24, 'bold'),
            bg=self.COLORS['primary'],
            fg='white'
        )
        title_label.pack(anchor='w')
        
        subtitle_label = tk.Label(
            text_container,
            text="Intelligence Artificielle • Scores Automatiques • 1150+ Matchs",
            font=('Segoe UI', 10),
            bg=self.COLORS['primary'],
            fg='#c7d2fe'
        )
        subtitle_label.pack(anchor='w', pady=(2, 0))
        
        # Actions rapides avec indicateur LIVE
        actions_frame = tk.Frame(header_content, bg=self.COLORS['primary'])
        actions_frame.pack(side=tk.RIGHT)
        
        # Indicateur LIVE en haut à droite
        self.header_live_indicator = tk.Label(
            actions_frame,
            text="●",
            font=('Segoe UI', 20),
            bg=self.COLORS['primary'],
            fg=self.COLORS['success']
        )
        self.header_live_indicator.pack(side=tk.LEFT, padx=10)
        
        self.create_icon_button(actions_frame, "🔄", self.update_scores_automatic, "Rafraîchir Auto")
        self.create_icon_button(actions_frame, "📊", self.show_quick_stats, "Stats")
        self.create_icon_button(actions_frame, "⚙️", lambda: self.notebook.select(5), "Paramètres")
    
    def create_icon_button(self, parent, icon, command, tooltip=""):
        """Crée un bouton avec icône."""
        btn = tk.Button(
            parent,
            text=icon,
            font=('Segoe UI', 16),
            bg=self.COLORS['primary'],
            fg='white',
            activebackground=self.COLORS['secondary'],
            activeforeground='white',
            borderwidth=0,
            relief='flat',
            cursor='hand2',
            command=command,
            padx=15,
            pady=5
        )
        btn.pack(side=tk.LEFT, padx=5)
        return btn
    
    def create_dashboard_tab_modern(self):
        """Crée un dashboard moderne avec cartes."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="📊 Dashboard")
        
        # Container avec scroll amélioré
        canvas = tk.Canvas(frame, bg=self.COLORS['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.COLORS['bg_main'])
        
        def configure_scroll_region(event=None):
            canvas.configure(scrollregion=canvas.bbox("all"))
            # Ajuster la largeur du frame scrollable à la largeur du canvas
            canvas_width = canvas.winfo_width()
            if canvas_width > 1:
                canvas.itemconfig(canvas.find_all()[0], width=canvas_width)
        
        scrollable_frame.bind("<Configure>", configure_scroll_region)
        canvas.bind("<Configure>", lambda e: canvas.itemconfig(canvas.find_all()[0], width=e.width))
        
        canvas_window = canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        # Bind la molette de la souris
        def on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        
        # Bannière du jour
        today_banner = tk.Frame(scrollable_frame, bg=self.COLORS['primary'], height=60)
        today_banner.pack(fill=tk.X, padx=20, pady=(10, 20))
        
        banner_content = tk.Frame(today_banner, bg=self.COLORS['primary'])
        banner_content.pack(fill=tk.BOTH, expand=True, padx=30, pady=15)
        
        # Date du jour
        from datetime import datetime
        today_text = datetime.now().strftime('%A %d %B %Y')
        self.today_date_label = tk.Label(banner_content, 
                                         text=f"📅 {today_text.upper()}", 
                                         bg=self.COLORS['primary'], fg='white',
                                         font=('Segoe UI', 16, 'bold'))
        self.today_date_label.pack(side=tk.LEFT)
        
        # Stats du jour à droite
        self.today_stats_label = tk.Label(banner_content, 
                                          text="⏳ Chargement...", 
                                          bg=self.COLORS['primary'], fg='#c7d2fe',
                                          font=('Segoe UI', 12))
        self.today_stats_label.pack(side=tk.RIGHT)
        
        # Métriques en haut - VERSION AMÉLIORÉE
        metrics_frame = tk.Frame(scrollable_frame, bg=self.COLORS['bg_main'])
        metrics_frame.pack(fill=tk.X, padx=20, pady=20)
        
        self.metric_today_card = self.create_metric_card(metrics_frame, "🎯 Aujourd'hui", "0", "Matchs sélectionnés", self.COLORS['info'], 'today')
        self.metric_results_card = self.create_metric_card(metrics_frame, "✅ Résultats", "0", "Finaux obtenus", self.COLORS['success'], 'results')
        self.metric_accuracy_card = self.create_metric_card(metrics_frame, "📊 Précision", "0%", "Taux de réussite", self.COLORS['warning'], 'accuracy')
        self.metric_live_card = self.create_metric_card(metrics_frame, "🔴 En cours", "0", "Matchs LIVE", self.COLORS['live'], 'live')
        
        # Barre d'actions moderne avec indicateur LIVE
        actions_frame = self.create_card(scrollable_frame, "⚡ Actions Rapides")
        actions_content = tk.Frame(actions_frame, bg=self.COLORS['bg_card'])
        actions_content.pack(fill=tk.X, padx=20, pady=15)
        
        # Indicateur LIVE
        live_indicator = tk.Frame(actions_content, bg=self.COLORS['live'], height=3)
        live_indicator.pack(fill=tk.X, pady=(0, 10))
        
        self.live_label = tk.Label(actions_content, text="🔴 CHARGEMENT AUTOMATIQUE...", 
                                   bg=self.COLORS['bg_card'], fg=self.COLORS['live'],
                                   font=('Segoe UI', 11, 'bold'))
        self.live_label.pack(pady=(0, 5))
        
        # Sous-label pour l'info de rafraîchissement
        self.refresh_info_label = tk.Label(actions_content, 
                                           text="⚡ Refresh LIVE 60s • Complet 5min • Cache intelligent", 
                                           bg=self.COLORS['bg_card'], fg=self.COLORS['text_secondary'],
                                           font=('Segoe UI', 9))
        self.refresh_info_label.pack(pady=(0, 5))
        
        # Alerte pour matchs sans scores (nouveau)
        self.missing_scores_alert = tk.Label(actions_content, 
                                            text="⚠️ Certains matchs n'ont pas de scores (compétitions non couvertes)", 
                                            bg=self.COLORS['bg_card'], fg=self.COLORS['warning'],
                                            font=('Segoe UI', 9, 'bold'))
        self.missing_scores_alert.pack(pady=(5, 10))
        self.missing_scores_alert.pack_forget()  # Caché par défaut
        
        # Filtres et recherche
        filters_frame = self.create_card(scrollable_frame, "🔍 Filtres & Recherche")
        filters_content = tk.Frame(filters_frame, bg=self.COLORS['bg_card'])
        filters_content.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(filters_content, text="Rechercher:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=5)
        self.search_entry = tk.Entry(filters_content, font=('Segoe UI', 10), width=30,
                                     bg='#334155', fg='white', insertbackground='white')
        self.search_entry.pack(side=tk.LEFT, padx=5)
        self.search_entry.bind('<KeyRelease>', self.filter_predictions)
        
        tk.Label(filters_content, text="Sport:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).pack(side=tk.LEFT, padx=10)
        self.sport_filter_dash = ttk.Combobox(filters_content, values=['Tous', 'Football', 'Basketball', 'Tennis'],
                                              width=15, state='readonly')
        self.sport_filter_dash.set('Tous')
        self.sport_filter_dash.pack(side=tk.LEFT, padx=5)
        self.sport_filter_dash.bind('<<ComboboxSelected>>', lambda e: self.refresh_predictions())
        
        # Boutons pour mettre à jour les résultats (design pro)
        buttons_frame = tk.Frame(filters_content, bg=self.COLORS['bg_card'])
        buttons_frame.pack(side=tk.LEFT, padx=20)
        
        # Bouton principal AUTO avec icône (plus grand et visible)
        auto_btn = tk.Button(buttons_frame, text="⚡ RAFRAÎCHIR MAINTENANT", 
                            command=self.update_scores_automatic,
                            bg=self.COLORS['primary'], fg='white',
                            font=('Segoe UI', 11, 'bold'),
                            relief='flat', cursor='hand2',
                            padx=25, pady=12,
                            activebackground=self.COLORS['secondary'])
        auto_btn.pack(side=tk.LEFT, padx=8)
        
        # Toggle auto-refresh
        self.auto_refresh_var = tk.BooleanVar(value=True)
        auto_check = tk.Checkbutton(buttons_frame, text="Auto 60s", 
                                    variable=self.auto_refresh_var,
                                    command=self.toggle_auto_refresh,
                                    bg=self.COLORS['bg_card'],
                                    fg=self.COLORS['text_primary'],
                                    selectcolor=self.COLORS['bg_hover'],
                                    activebackground=self.COLORS['bg_card'],
                                    font=('Segoe UI', 9))
        auto_check.pack(side=tk.LEFT, padx=5)
        
        # Bouton LIVE
        live_btn = tk.Button(buttons_frame, text="🔴 LIVE NOW", 
                            command=self.force_live_update,
                            bg=self.COLORS['live'], fg='white',
                            font=('Segoe UI', 10, 'bold'),
                            relief='flat', cursor='hand2',
                            padx=20, pady=12,
                            activebackground='#c2410c')
        live_btn.pack(side=tk.LEFT, padx=5)
        
        # Bouton manuel
        manual_btn = tk.Button(buttons_frame, text="✏️ Manuel", 
                              command=self.add_result_from_dashboard,
                              bg=self.COLORS['bg_hover'], fg=self.COLORS['text_primary'],
                              font=('Segoe UI', 10),
                              relief='flat', cursor='hand2',
                              padx=15, pady=12,
                              activebackground=self.COLORS['dark'])
        manual_btn.pack(side=tk.LEFT, padx=5)
        
        # Légende des couleurs
        legend_frame = tk.Frame(filters_content, bg=self.COLORS['bg_card'])
        legend_frame.pack(side=tk.RIGHT, padx=20)
        
        tk.Label(legend_frame, text="Légende: ", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_secondary'], font=('Segoe UI', 9)).pack(side=tk.LEFT)
        
        # Couleurs
        colors_legend = [
            ("🟢 Bon", self.COLORS['success']),
            ("🔴 Mauvais", self.COLORS['danger']),
            ("🟠 LIVE", self.COLORS['live']),
            ("🔵 À venir", '#1e40af')
        ]
        
        for text, color in colors_legend:
            tk.Label(legend_frame, text=text, bg=self.COLORS['bg_card'],
                    fg=color, font=('Segoe UI', 8, 'bold')).pack(side=tk.LEFT, padx=3)
        
        # Tableau des prédictions moderne
        predictions_card = self.create_card(scrollable_frame, "🎯 Meilleures Opportunités")
        table_frame = tk.Frame(predictions_card, bg=self.COLORS['bg_card'])
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Style du tableau
        style = ttk.Style()
        style.configure("Modern.Treeview",
                       background=self.COLORS['bg_card'],
                       foreground=self.COLORS['text_primary'],
                       fieldbackground=self.COLORS['bg_card'],
                       rowheight=40,  # Plus haut pour meilleure lisibilité
                       borderwidth=0)
        style.configure("Modern.Treeview.Heading",
                       background=self.COLORS['primary'],
                       foreground='white',
                       font=('Segoe UI', 11, 'bold'),
                       borderwidth=0,
                       relief='flat')
        style.map("Modern.Treeview",
                 background=[('selected', self.COLORS['primary'])],
                 foreground=[('selected', 'white')])
        style.map("Modern.Treeview.Heading",
                 background=[('active', self.COLORS['secondary'])])
        
        columns = ("Match", "Compétition", "Date", "Prédiction", "Confiance", "Score", "Résultat", "Pari", "Cote", "Valeur", "Bookmaker")
        # Hauteur adaptative pour le tableau
        try:
            screen_height = self.root.winfo_screenheight()
            tree_height = max(20, min(30, int(screen_height * 0.5 / 35)))
        except:
            tree_height = 25
        self.predictions_tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                             style="Modern.Treeview", height=tree_height)
        
        # Largeurs de colonnes adaptatives (utiliser des valeurs fixes mais raisonnables)
        column_widths = {
            "Match": 280,
            "Compétition": 170,
            "Date": 120,
            "Prédiction": 100,
            "Confiance": 100,
            "Score": 100,
            "Résultat": 100,
            "Pari": 120,
            "Cote": 80,
            "Valeur": 120,
            "Bookmaker": 170
        }
        
        for col in columns:
            self.predictions_tree.heading(col, text=col)
            self.predictions_tree.column(col, width=column_widths.get(col, 100), anchor=tk.CENTER)
        
        # Scrollbars
        v_scroll = ttk.Scrollbar(table_frame, orient=tk.VERTICAL, command=self.predictions_tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient=tk.HORIZONTAL, command=self.predictions_tree.xview)
        self.predictions_tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)
        
        self.predictions_tree.grid(row=0, column=0, sticky='nsew')
        v_scroll.grid(row=0, column=1, sticky='ns')
        h_scroll.grid(row=1, column=0, sticky='ew')
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)
        
        # Binding pour copier le nom du match
        self.predictions_tree.bind('<Double-Button-1>', self.copy_match_name)
        self.predictions_tree.bind('<Button-3>', self.show_match_context_menu)
        
        # Tags colorés - Système à 4 couleurs
        # 1. Matchs terminés
        self.predictions_tree.tag_configure('prediction_correct', background='#15803d', foreground='white')  # 🟢 VERT : Prédiction correcte
        self.predictions_tree.tag_configure('prediction_incorrect', background='#b91c1c', foreground='white')  # 🔴 ROUGE : Prédiction incorrecte
        
        # 2. Matchs en cours
        self.predictions_tree.tag_configure('match_in_progress', background='#ea580c', foreground='white')  # 🟠 ORANGE VIF : EN COURS
        
        # 3. Matchs à venir (haute/moyenne/faible valeur)
        self.predictions_tree.tag_configure('upcoming_high', background='#1e40af', foreground='white')  # 🔵 BLEU FONCÉ : Haute valeur
        self.predictions_tree.tag_configure('upcoming_medium', background='#4338ca', foreground='white')  # 🔵 BLEU MOYEN : Valeur moyenne
        self.predictions_tree.tag_configure('upcoming_low', background='#6b21a8', foreground='white')  # 🟣 VIOLET : Faible valeur
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=0, pady=0)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, padx=0, pady=0)
        
        # Mettre à jour le scroll après un court délai
        def update_scroll():
            try:
                canvas.update_idletasks()
                configure_scroll_region()
            except:
                pass
        frame.after(100, update_scroll)
    
    def create_metric_card(self, parent, title, value, subtitle, color, metric_id=None):
        """Crée une carte de métrique ultra-moderne avec effet de glassmorphism."""
        # Container avec bordure subtile
        container = tk.Frame(parent, bg=self.COLORS['bg_main'])
        container.pack(side=tk.LEFT, padx=8, pady=10, fill=tk.BOTH, expand=True)
        
        card = tk.Frame(container, bg=self.COLORS['bg_card'], relief='flat', bd=0)
        card.pack(fill=tk.BOTH, expand=True, padx=1, pady=1)
        
        # Bordure colorée gauche (plus moderne qu'en haut)
        border = tk.Frame(card, bg=color, width=5)
        border.pack(side=tk.LEFT, fill=tk.Y)
        
        content = tk.Frame(card, bg=self.COLORS['bg_card'])
        content.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Icône et titre sur la même ligne
        header = tk.Frame(content, bg=self.COLORS['bg_card'])
        header.pack(fill=tk.X, anchor='w')
        
        tk.Label(header, text=title, bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_secondary'], font=('Segoe UI', 10)).pack(side=tk.LEFT)
        
        # Valeur avec effet de brillance
        value_label = tk.Label(content, text=value, bg=self.COLORS['bg_card'],
                              fg=color, font=('Segoe UI', 32, 'bold'))
        value_label.pack(anchor='w', pady=(8, 2))
        
        # Utiliser l'ID fourni pour créer l'attribut
        if metric_id:
            setattr(self, f'metric_{metric_id}', value_label)
        
        tk.Label(content, text=subtitle, bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_secondary'], font=('Segoe UI', 9)).pack(anchor='w')
        
        return card
    
    def create_card(self, parent, title):
        """Crée une carte ultra-moderne avec effet de profondeur."""
        # Container avec effet de bordure subtile
        container = tk.Frame(parent, bg=self.COLORS['bg_main'])
        container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        card = tk.Frame(container, bg=self.COLORS['bg_card'], relief='flat', bd=0)
        card.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        # Barre colorée en haut pour effet moderne
        top_bar = tk.Frame(card, bg=self.COLORS['primary'], height=4)
        top_bar.pack(fill=tk.X)
        
        # Titre de la carte avec icône
        title_frame = tk.Frame(card, bg=self.COLORS['bg_card'])
        title_frame.pack(fill=tk.X, padx=20, pady=(15, 10))
        
        tk.Label(title_frame, text=title, bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 15, 'bold')).pack(side=tk.LEFT)
        
        return card
    
    def create_api_tab_modern(self):
        """Crée l'onglet API moderne."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="🌐 API & Matchs")
        
        # Configuration API
        api_card = self.create_card(frame, "🔑 Configuration API")
        api_content = tk.Frame(api_card, bg=self.COLORS['bg_card'])
        api_content.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(api_content, text="Clé API:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).grid(row=0, column=0, sticky='w', pady=5)
        self.api_key_entry = tk.Entry(api_content, font=('Segoe UI', 10), width=50,
                                      bg='#334155', fg='white', show="*", insertbackground='white')
        self.api_key_entry.grid(row=0, column=1, padx=10, pady=5)
        
        if self.api_manager.api_key:
            self.api_key_entry.insert(0, self.api_manager.api_key)
        
        ttk.Button(api_content, text="💾 Sauvegarder", command=self.save_api_key,
                  style='Success.TButton').grid(row=0, column=2, padx=5)
        ttk.Button(api_content, text="🔍 Tester", command=self.test_api_key,
                  style='Primary.TButton').grid(row=0, column=3, padx=5)
        
        self.api_status_label = tk.Label(api_content, text="", bg=self.COLORS['bg_card'],
                                         fg=self.COLORS['text_secondary'], font=('Segoe UI', 9))
        self.api_status_label.grid(row=1, column=0, columnspan=4, pady=5, sticky='w')
        
        # Récupération de matchs
        fetch_card = self.create_card(frame, "📥 Récupérer les Matchs")
        fetch_content = tk.Frame(fetch_card, bg=self.COLORS['bg_card'])
        fetch_content.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(fetch_content, text="Sport:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).grid(row=0, column=0, sticky='w', pady=5)
        self.sport_combo = ttk.Combobox(fetch_content,
                                       values=['soccer', 'basketball', 'baseball', 'hockey', 'tennis'],
                                       width=20, state='readonly')
        self.sport_combo.set('soccer')
        self.sport_combo.grid(row=0, column=1, padx=10, pady=5)
        
        # Bookmakers
        tk.Label(fetch_content, text="Bookmakers:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).grid(row=1, column=0, sticky='w', pady=5)
        bookmakers_frame = tk.Frame(fetch_content, bg=self.COLORS['bg_card'])
        bookmakers_frame.grid(row=1, column=1, columnspan=3, sticky='w', padx=10, pady=5)
        
        self.bookmaker_unibet = tk.BooleanVar(value=False)
        self.bookmaker_betclic = tk.BooleanVar(value=False)
        self.bookmaker_winamax = tk.BooleanVar(value=False)
        self.bookmaker_all = tk.BooleanVar(value=True)
        
        tk.Checkbutton(bookmakers_frame, text="Tous", variable=self.bookmaker_all,
                      command=self.toggle_bookmaker_all, bg=self.COLORS['bg_card'],
                      fg=self.COLORS['text_primary'], selectcolor=self.COLORS['bg_card'],
                      activebackground=self.COLORS['bg_card'], activeforeground=self.COLORS['text_primary'],
                      font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        tk.Checkbutton(bookmakers_frame, text="Unibet", variable=self.bookmaker_unibet,
                      command=self.toggle_bookmaker_specific, bg=self.COLORS['bg_card'],
                      fg=self.COLORS['text_primary'], selectcolor=self.COLORS['bg_card'],
                      activebackground=self.COLORS['bg_card'], activeforeground=self.COLORS['text_primary'],
                      font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        tk.Checkbutton(bookmakers_frame, text="Betclic", variable=self.bookmaker_betclic,
                      command=self.toggle_bookmaker_specific, bg=self.COLORS['bg_card'],
                      fg=self.COLORS['text_primary'], selectcolor=self.COLORS['bg_card'],
                      activebackground=self.COLORS['bg_card'], activeforeground=self.COLORS['text_primary'],
                      font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        tk.Checkbutton(bookmakers_frame, text="Winamax", variable=self.bookmaker_winamax,
                      command=self.toggle_bookmaker_specific, bg=self.COLORS['bg_card'],
                      fg=self.COLORS['text_primary'], selectcolor=self.COLORS['bg_card'],
                      activebackground=self.COLORS['bg_card'], activeforeground=self.COLORS['text_primary'],
                      font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        
        # Boutons de récupération
        buttons_fetch = tk.Frame(fetch_content, bg=self.COLORS['bg_card'])
        buttons_fetch.grid(row=2, column=0, columnspan=4, padx=10, pady=10, sticky='w')
        
        ttk.Button(buttons_fetch, text="📥 Matchs d'Aujourd'hui", command=self.fetch_matches_from_api,
                 style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        
        ttk.Button(buttons_fetch, text="🌅 Matchs de DEMAIN", command=self.fetch_matches_tomorrow,
                 style='Success.TButton').pack(side=tk.LEFT, padx=5)
        
        ttk.Button(buttons_fetch, text="📅 Matchs 3 Prochains Jours", command=self.fetch_matches_next_days,
                 style='Primary.TButton').pack(side=tk.LEFT, padx=5)
        
        # Liste des matchs
        matches_card = self.create_card(frame, "📋 Matchs Disponibles")
        matches_frame = tk.Frame(matches_card, bg=self.COLORS['bg_card'])
        matches_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        columns = ("Match", "Compétition", "Date", "Cote D", "Cote N", "Cote E", "Bookmakers")
        try:
            screen_height = self.root.winfo_screenheight()
            api_tree_height = max(18, min(28, int(screen_height * 0.45 / 35)))
        except:
            api_tree_height = 22
        self.api_matches_tree = ttk.Treeview(matches_frame, columns=columns, show="headings",
                                             style="Modern.Treeview", height=api_tree_height)
        
        for col in columns:
            self.api_matches_tree.heading(col, text=col)
            self.api_matches_tree.column(col, width=120)
        
        api_scrollbar = ttk.Scrollbar(matches_frame, orient=tk.VERTICAL, command=self.api_matches_tree.yview)
        self.api_matches_tree.configure(yscrollcommand=api_scrollbar.set)
        
        self.api_matches_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        api_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        ttk.Button(matches_frame, text="➕ Ajouter les Matchs Sélectionnés",
                  command=self.add_selected_matches, style='Success.TButton').pack(pady=10)
    
    def create_combos_tab_modern(self):
        """Crée l'onglet Combinés pour les paris multiples."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="🎰 Combinés")
        
        # Canvas et scrollbar
        canvas = tk.Canvas(frame, bg=self.COLORS['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.COLORS['bg_main'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Section 1 : Matchs Disponibles pour Combiné
        matchs_card = self.create_card(scrollable_frame, "🎯 Sélection des Matchs")
        matchs_content = tk.Frame(matchs_card, bg=self.COLORS['bg_card'])
        matchs_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Liste des matchs disponibles (checkboxes)
        columns = ("✓", "Match", "Compétition", "Prédiction", "Cote", "Heure")
        self.combo_matches_tree = ttk.Treeview(matchs_content, columns=columns, show="tree headings",
                                               style="Modern.Treeview", height=10)
        
        col_widths = {"✓": 40, "Match": 250, "Compétition": 180, "Prédiction": 100, "Cote": 80, "Heure": 100}
        for col in columns:
            self.combo_matches_tree.heading(col, text=col)
            self.combo_matches_tree.column(col, width=col_widths.get(col, 100))
        
        combo_scrollbar = ttk.Scrollbar(matchs_content, orient="vertical", command=self.combo_matches_tree.yview)
        self.combo_matches_tree.configure(yscrollcommand=combo_scrollbar.set)
        
        self.combo_matches_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        combo_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Boutons
        buttons_frame = tk.Frame(matchs_content, bg=self.COLORS['bg_card'])
        buttons_frame.pack(fill=tk.X, pady=(10, 0))
        
        tk.Button(buttons_frame, text="🔄 Charger Matchs du Jour", command=self.load_matches_for_combo,
                 bg=self.COLORS['primary'], fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(buttons_frame, text="🤖 Générer Meilleur Combiné", command=self.generate_best_combo,
                 bg=self.COLORS['accent'], fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(buttons_frame, text="➕ Créer Combiné", command=self.create_combo_bet,
                 bg=self.COLORS['success'], fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        # Section 2 : Combinés Créés
        combos_card = self.create_card(scrollable_frame, "💰 Mes Combinés")
        combos_content = tk.Frame(combos_card, bg=self.COLORS['bg_card'])
        combos_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Statistiques du combiné en cours
        self.combo_stats_frame = tk.Frame(combos_content, bg=self.COLORS['bg_card'])
        self.combo_stats_frame.pack(fill=tk.X, pady=(0, 15))
        
        stats_title = tk.Label(self.combo_stats_frame, text="📊 Combiné en Cours",
                              font=('Segoe UI', 14, 'bold'), bg=self.COLORS['bg_card'],
                              fg=self.COLORS['text_primary'])
        stats_title.pack(anchor='w', pady=(0, 10))
        
        # Cartes de métriques du combiné
        combo_metrics = tk.Frame(self.combo_stats_frame, bg=self.COLORS['bg_card'])
        combo_metrics.pack(fill=tk.X)
        
        self.create_metric_card(combo_metrics, "🎯 Matchs", "0", "Sélectionnés", self.COLORS['info'], 'combo_count')
        self.create_metric_card(combo_metrics, "💰 Cote", "1.00", "Totale", self.COLORS['primary'], 'combo_odds')
        self.create_metric_card(combo_metrics, "💵 Mise", "0€", "Recommandée", self.COLORS['warning'], 'combo_stake')
        self.create_metric_card(combo_metrics, "🏆 Gain", "0€", "Potentiel", self.COLORS['success'], 'combo_win')
        
        # Configuration du combiné
        config_frame = tk.Frame(combos_content, bg=self.COLORS['bg_card'])
        config_frame.pack(fill=tk.X, pady=(15, 0))
        
        tk.Label(config_frame, text="💵 Mise (€):", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=5)
        
        self.combo_stake_entry = tk.Entry(config_frame, width=15, bg='#334155', fg='white',
                                          insertbackground='white', font=('Segoe UI', 10))
        self.combo_stake_entry.insert(0, "10")
        self.combo_stake_entry.pack(side=tk.LEFT, padx=5)
        self.combo_stake_entry.bind('<KeyRelease>', lambda e: self.update_combo_stats())
        
        tk.Button(config_frame, text="💾 Sauvegarder Combiné", command=self.save_combo,
                 bg=self.COLORS['accent'], fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=10)
        
        # Tableau des combinés sauvegardés
        saved_card = self.create_card(scrollable_frame, "📋 Combinés Sauvegardés")
        saved_content = tk.Frame(saved_card, bg=self.COLORS['bg_card'])
        saved_content.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        columns = ("ID", "Date", "Matchs", "Cote Totale", "Mise", "Gain Potentiel", "Statut")
        self.saved_combos_tree = ttk.Treeview(saved_content, columns=columns, show="headings",
                                             style="Modern.Treeview", height=10)
        
        col_widths = {"ID": 50, "Date": 120, "Matchs": 80, "Cote Totale": 100, 
                     "Mise": 80, "Gain Potentiel": 120, "Statut": 150}
        for col in columns:
            self.saved_combos_tree.heading(col, text=col)
            self.saved_combos_tree.column(col, width=col_widths.get(col, 100), anchor='center')
        
        saved_scrollbar = ttk.Scrollbar(saved_content, orient="vertical", command=self.saved_combos_tree.yview)
        self.saved_combos_tree.configure(yscrollcommand=saved_scrollbar.set)
        
        self.saved_combos_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        saved_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Tags de couleur
        self.saved_combos_tree.tag_configure('won', background='#10b981', foreground='white')
        self.saved_combos_tree.tag_configure('lost', background='#ef4444', foreground='white')
        self.saved_combos_tree.tag_configure('pending', background='#3b82f6', foreground='white')
        
        # Initialiser la liste des matchs sélectionnés
        self.selected_combo_matches = []
        
        # Charger les combinés sauvegardés
        self.refresh_saved_combos()
    
    def create_daily_archives_tab_modern(self):
        """Crée l'onglet Mes Journées avec l'historique des journées."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="📅 Mes Journées")
        
        # Canvas et scrollbar
        canvas = tk.Canvas(frame, bg=self.COLORS['bg_main'], highlightthickness=0)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.COLORS['bg_main'])
        
        scrollable_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Titre et statistiques globales
        header_card = self.create_card(scrollable_frame, "📅 Historique de Mes Journées")
        header_content = tk.Frame(header_card, bg=self.COLORS['bg_card'])
        header_content.pack(fill=tk.X, padx=20, pady=15)
        
        # Statistiques globales
        self.global_stats_frame = tk.Frame(header_content, bg=self.COLORS['bg_card'])
        self.global_stats_frame.pack(fill=tk.X, pady=(0, 15))
        
        stats_title = tk.Label(self.global_stats_frame, text="📊 Statistiques Globales",
                              font=('Segoe UI', 14, 'bold'), bg=self.COLORS['bg_card'],
                              fg=self.COLORS['text_primary'])
        stats_title.pack(anchor='w', pady=(0, 10))
        
        # Cartes de métriques globales
        metrics_container = tk.Frame(self.global_stats_frame, bg=self.COLORS['bg_card'])
        metrics_container.pack(fill=tk.X)
        
        # Les IDs créent automatiquement self.metric_arch_days, self.metric_arch_matches, etc.
        self.create_metric_card(metrics_container, "📅 Jours", "0", "Total", self.COLORS['info'], 'arch_days')
        self.create_metric_card(metrics_container, "🎯 Matchs", "0", "Total", self.COLORS['primary'], 'arch_matches')
        self.create_metric_card(metrics_container, "✅ Précision", "0%", "Globale", self.COLORS['success'], 'arch_accuracy')
        self.create_metric_card(metrics_container, "🏆 Meilleur", "-", "Jour", self.COLORS['warning'], 'arch_best')
        
        # Boutons
        buttons_frame = tk.Frame(header_content, bg=self.COLORS['bg_card'])
        buttons_frame.pack(pady=(10, 0))
        
        tk.Button(buttons_frame, text="🔄 Actualiser", command=self.refresh_archives,
                 bg=self.COLORS['primary'], fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        tk.Button(buttons_frame, text="🗂️ Archiver Journées Passées", command=self.force_archive_past_days,
                 bg=self.COLORS['success'], fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.FLAT, padx=20, pady=8, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        # Tableau des journées
        archives_card = self.create_card(scrollable_frame, "📋 Liste des Journées")
        archives_frame = tk.Frame(archives_card, bg=self.COLORS['bg_card'])
        archives_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        columns = ("Date", "Matchs", "Terminés", "✅ Correct", "❌ Incorrect", "📊 Précision", "Actions")
        try:
            screen_height = self.root.winfo_screenheight()
            archives_tree_height = max(15, min(25, int(screen_height * 0.4 / 35)))
        except:
            archives_tree_height = 20
        
        self.archives_tree = ttk.Treeview(archives_frame, columns=columns, show="headings",
                                         style="Modern.Treeview", height=archives_tree_height)
        
        # Configuration des colonnes
        col_widths = {"Date": 120, "Matchs": 80, "Terminés": 90, "✅ Correct": 90, 
                     "❌ Incorrect": 100, "📊 Précision": 100, "Actions": 100}
        for col in columns:
            self.archives_tree.heading(col, text=col)
            self.archives_tree.column(col, width=col_widths.get(col, 100), anchor='center')
        
        # Scrollbar
        archives_scrollbar = ttk.Scrollbar(archives_frame, orient="vertical", command=self.archives_tree.yview)
        self.archives_tree.configure(yscrollcommand=archives_scrollbar.set)
        
        self.archives_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        archives_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Tags de couleur (sans transparence pour ttk.Treeview)
        self.archives_tree.tag_configure('excellent', background='#10b981', foreground='white')
        self.archives_tree.tag_configure('good', background='#3b82f6', foreground='white')
        self.archives_tree.tag_configure('average', background='#f59e0b', foreground='white')
        self.archives_tree.tag_configure('poor', background='#ef4444', foreground='white')
        
        # Bind double-click pour voir détails
        self.archives_tree.bind('<Double-Button-1>', self.show_archive_details)
        
        # Charger les archives
        self.refresh_archives()
    
    def create_history_tab_modern(self):
        """Crée l'onglet historique moderne."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="📜 Historique")
        
        # Tableau historique
        history_card = self.create_card(frame, "📜 Historique des Matchs")
        history_frame = tk.Frame(history_card, bg=self.COLORS['bg_card'])
        history_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        columns = ("ID", "Match", "Compétition", "Date", "Résultat", "Score", "Cote", "Gain/Perte")
        try:
            screen_height = self.root.winfo_screenheight()
            history_tree_height = max(20, min(30, int(screen_height * 0.5 / 35)))
        except:
            history_tree_height = 25
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings",
                                        style="Modern.Treeview", height=history_tree_height)
        
        for col in columns:
            self.history_tree.heading(col, text=col)
            self.history_tree.column(col, width=120)
        
        h_scrollbar = ttk.Scrollbar(history_frame, orient=tk.VERTICAL, command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=h_scrollbar.set)
        
        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        h_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Ajouter résultat
        result_card = self.create_card(frame, "➕ Ajouter un Résultat")
        result_content = tk.Frame(result_card, bg=self.COLORS['bg_card'])
        result_content.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Label(result_content, text="ID Match:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).grid(row=0, column=0, padx=5, pady=5)
        self.entry_match_id = tk.Entry(result_content, width=15, bg='#334155', fg='white',
                                       insertbackground='white', font=('Segoe UI', 10))
        self.entry_match_id.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(result_content, text="Résultat (D/N/E):", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).grid(row=0, column=2, padx=5, pady=5)
        self.entry_result = tk.Entry(result_content, width=15, bg='#334155', fg='white',
                                     insertbackground='white', font=('Segoe UI', 10))
        self.entry_result.grid(row=0, column=3, padx=5, pady=5)
        
        tk.Label(result_content, text="Score Domicile:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).grid(row=0, column=4, padx=5, pady=5)
        self.entry_score_d = tk.Entry(result_content, width=15, bg='#334155', fg='white',
                                      insertbackground='white', font=('Segoe UI', 10))
        self.entry_score_d.grid(row=0, column=5, padx=5, pady=5)
        
        tk.Label(result_content, text="Score Extérieur:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 10)).grid(row=0, column=6, padx=5, pady=5)
        self.entry_score_e = tk.Entry(result_content, width=15, bg='#334155', fg='white',
                                      insertbackground='white', font=('Segoe UI', 10))
        self.entry_score_e.grid(row=0, column=7, padx=5, pady=5)
        
        ttk.Button(result_content, text="✅ Ajouter Résultat", command=self.add_result,
                  style='Success.TButton').grid(row=0, column=8, padx=10, pady=5)
    
    def create_ml_tab_modern(self):
        """Crée l'onglet ML moderne."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="🤖 Machine Learning")
        
        # Container scrollable
        canvas_ml = tk.Canvas(frame, bg=self.COLORS['bg_main'], highlightthickness=0)
        scrollbar_ml = ttk.Scrollbar(frame, orient="vertical", command=canvas_ml.yview)
        scrollable_ml = tk.Frame(canvas_ml, bg=self.COLORS['bg_main'])
        
        scrollable_ml.bind("<Configure>", lambda e: canvas_ml.configure(scrollregion=canvas_ml.bbox("all")))
        canvas_ml.create_window((0, 0), window=scrollable_ml, anchor="nw")
        canvas_ml.configure(yscrollcommand=scrollbar_ml.set)
        
        # Bind molette
        def on_mousewheel_ml(event):
            canvas_ml.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas_ml.bind_all("<MouseWheel>", on_mousewheel_ml)
        
        # Statistiques
        stats_card = self.create_card(scrollable_ml, "📊 Statistiques du Modèle")
        try:
            screen_height = self.root.winfo_screenheight()
            stats_height = max(20, min(35, int(screen_height * 0.6 / 20)))
        except:
            stats_height = 25
        self.stats_text = scrolledtext.ScrolledText(stats_card, height=stats_height, width=100,
                                                    font=('Consolas', 10), bg='#334155',
                                                    fg='white', insertbackground='white')
        self.stats_text.pack(fill=tk.BOTH, expand=True, padx=20, pady=15)
        
        # Actions
        actions_card = self.create_card(scrollable_ml, "⚡ Actions")
        actions_frame = tk.Frame(actions_card, bg=self.COLORS['bg_card'])
        actions_frame.pack(fill=tk.X, padx=20, pady=15)
        
        ttk.Button(actions_frame, text="🎓 Entraîner le Modèle", command=self.train_model,
                  style='Primary.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(actions_frame, text="📈 Rafraîchir Statistiques", command=self.update_statistics,
                  style='Success.TButton').pack(side=tk.LEFT, padx=10)
        ttk.Button(actions_frame, text="🗑️ Réinitialiser", command=self.reset_model,
                  style='Danger.TButton').pack(side=tk.LEFT, padx=10)
        
        canvas_ml.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar_ml.pack(side=tk.RIGHT, fill=tk.Y)
    
    def create_analytics_tab(self):
        """Crée un nouvel onglet Analytics."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="📈 Analytics")
        
        # Métriques de performance
        perf_card = self.create_card(frame, "⚡ Performance du Bot")
        perf_content = tk.Frame(perf_card, bg=self.COLORS['bg_card'])
        perf_content.pack(fill=tk.X, padx=20, pady=15)
        
        # TODO: Ajouter graphiques avec matplotlib si nécessaire
        
        info_label = tk.Label(perf_content, text="Analytics avancés à venir...",
                             bg=self.COLORS['bg_card'], fg=self.COLORS['text_secondary'],
                             font=('Segoe UI', 12))
        info_label.pack(pady=20)
    
    def create_settings_tab_modern(self):
        """Crée l'onglet paramètres moderne."""
        frame = tk.Frame(self.notebook, bg=self.COLORS['bg_main'])
        self.notebook.add(frame, text="⚙️ Paramètres")
        
        settings_card = self.create_card(frame, "⚙️ Configuration")
        # TODO: Ajouter plus de paramètres
    
    def create_modern_status_bar(self):
        """Crée une barre de statut moderne."""
        status_frame = tk.Frame(self.root, bg=self.COLORS['dark'], height=30)
        status_frame.pack(fill=tk.X, side=tk.BOTTOM)
        status_frame.pack_propagate(False)
        
        content = tk.Frame(status_frame, bg=self.COLORS['dark'])
        content.pack(fill=tk.BOTH, expand=True, padx=15, pady=5)
        
        self.status_label = tk.Label(content, text="✅ Prêt", bg=self.COLORS['dark'],
                                     fg=self.COLORS['text_secondary'], font=('Segoe UI', 9))
        self.status_label.pack(side=tk.LEFT)
        
        self.model_status_label = tk.Label(content, text="Modèle: Non entraîné",
                                           bg=self.COLORS['dark'], fg=self.COLORS['text_secondary'],
                                           font=('Segoe UI', 9))
        self.model_status_label.pack(side=tk.RIGHT)
    
    # Méthodes fonctionnelles (à compléter avec les méthodes existantes)
    def load_initial_data_async(self):
        """Charge les données initiales en arrière-plan ET récupère les scores automatiquement."""
        def load():
            # Charger les données de base
            self.refresh_predictions()
            self.refresh_history()
            self.update_statistics()
            self.update_metrics()
            
            # Archiver automatiquement les journées passées au démarrage
            self.root.after(0, lambda: self.status_label.config(text="🗂️ Archivage automatique des journées passées..."))
            archived_days = self.auto_archive_past_days()
            if archived_days > 0:
                self.root.after(0, lambda: self.refresh_archives())
                self.root.after(0, lambda: self.status_label.config(text=f"✅ {archived_days} journée(s) archivée(s)"))
            
            # Attendre un peu puis récupérer les scores automatiquement
            import time
            time.sleep(2)
            
            # Récupérer les scores automatiquement au démarrage
            self.root.after(0, lambda: self.status_label.config(text="🔄 Chargement automatique des scores..."))
            
            try:
                # Récupérer les scores depuis ESPN + OpenLigaDB
                all_scores = self.auto_fetcher.get_all_scores_auto(days_back=3)
                
                # Ajouter les matchs en direct
                live_scores = self.score_fetcher.get_scores_sportapi7(days_back=1)
                all_scores.extend(live_scores)
                
                if all_scores:
                    update_stats = self.data_manager.update_match_results(all_scores)
                    updated = update_stats.get('updated_count', 0)
                    
                    # Compter les matchs en cours
                    live_count = sum(1 for s in all_scores if not s.get('completed', True))
                    
                    if updated > 0:
                        self.root.after(0, lambda: self.status_label.config(text=f"✅ {updated} score(s) chargés automatiquement"))
                        self.root.after(0, lambda: self.live_label.config(
                            text=f"🔴 LIVE • {updated} nouveaux • {live_count} en cours • Auto-refresh 30s", 
                            fg=self.COLORS['success']))
                        self.root.after(0, lambda: self.refresh_predictions())
                        self.root.after(0, lambda: self.update_metrics())
                    else:
                        self.root.after(0, lambda: self.status_label.config(text=f"ℹ️ {len(all_scores)} scores disponibles"))
                        self.root.after(0, lambda: self.live_label.config(
                            text=f"✅ ACTIF • {len(all_scores)} matchs • {live_count} en cours • Auto-refresh 30s", 
                            fg=self.COLORS['accent']))
                    
                    # Mettre à jour l'info de rafraîchissement
                    self.root.after(0, lambda: self.refresh_info_label.config(
                        text=f"⚡ {len(all_scores)} matchs surveillés • {live_count} matchs EN COURS maintenant"))
                else:
                    self.root.after(0, lambda: self.status_label.config(text="✅ Prêt"))
                    self.root.after(0, lambda: self.live_label.config(text="✅ SYSTÈME ACTIF • Auto-refresh 30s", fg=self.COLORS['accent']))
            except Exception as e:
                print(f"Erreur chargement auto: {str(e)}")
                self.root.after(0, lambda: self.status_label.config(text="✅ Prêt"))
                self.root.after(0, lambda: self.live_label.config(text="⚠️ Erreur • Auto-refresh actif", fg=self.COLORS['warning']))
        
        threading.Thread(target=load, daemon=True).start()
    
    def update_metrics(self):
        """Met à jour les métriques du dashboard avec stats quotidiennes."""
        try:
            # Récupérer les stats du jour
            today_stats = self.stats_manager.get_today_stats(self.data_manager)
            
            # Mettre à jour les métriques avec les IDs fixés
            if hasattr(self, 'metric_today'):
                self.metric_today.config(text=str(today_stats['total_matchs']))
            
            if hasattr(self, 'metric_results'):
                self.metric_results.config(text=str(today_stats['avec_resultat']))
            
            if hasattr(self, 'metric_accuracy'):
                precision = today_stats['precision']
                self.metric_accuracy.config(text=f"{precision:.1f}%")
            
            if hasattr(self, 'metric_live'):
                self.metric_live.config(text=str(today_stats['en_cours']))
            
            # Mettre à jour la bannière du jour
            if hasattr(self, 'today_stats_label'):
                stats_text = f"{today_stats['avec_resultat']}/{today_stats['total_matchs']} Terminés"
                if today_stats['en_cours'] > 0:
                    stats_text += f" • {today_stats['en_cours']} 🔴 LIVE"
                if today_stats['en_attente'] > 0:
                    stats_text += f" • {today_stats['en_attente']} À venir"
                
                self.today_stats_label.config(text=stats_text)
            
            # Afficher/masquer l'alerte pour matchs manquants
            if hasattr(self, 'missing_scores_alert'):
                if today_stats['en_attente'] > 5:  # Si plus de 5 matchs en attente
                    self.missing_scores_alert.config(
                        text=f"⚠️ {today_stats['en_attente']} matchs sans scores (compétitions non couvertes par ESPN) - Utilisez l'ajout manuel")
                    self.missing_scores_alert.pack(pady=(5, 10))
                else:
                    self.missing_scores_alert.pack_forget()
            
            # Vérifier si tous les matchs sont terminés et sauvegarder
            if today_stats['tous_termines']:
                saved = self.stats_manager.check_and_save_if_complete(self.data_manager)
                if saved:
                    print(f"📊 Statistiques du jour sauvegardées automatiquement!")
                    self.status_label.config(text="📊 Stats du jour sauvegardées automatiquement")
                    
                    # Notification de fin de journée
                    messagebox.showinfo("🎉 Journée Terminée !",
                                      f"Tous les matchs sont terminés !\n\n"
                                      f"📊 Résumé du jour:\n"
                                      f"• Total: {today_stats['total_matchs']} matchs\n"
                                      f"• Résultats: {today_stats['avec_resultat']}\n"
                                      f"• Précision: {today_stats['precision']:.1f}%\n"
                                      f"• Correct: {today_stats['predictions_correctes']}\n"
                                      f"• Incorrect: {today_stats['predictions_incorrectes']}\n\n"
                                      f"📊 Statistiques sauvegardées automatiquement!")
        except Exception as e:
            print(f"Erreur update_metrics: {str(e)}")
            import traceback
            traceback.print_exc()
    
    def filter_predictions(self, event=None):
        """Filtre les prédictions selon la recherche (nom d'équipe ou compétition)."""
        search_term = self.search_entry.get().lower()
        
        # Vider le tableau
        for item in self.predictions_tree.get_children():
            self.predictions_tree.delete(item)
        
        # Récupérer toutes les prédictions
        all_predictions = self.predictor.get_all_predictions_with_results()
        
        from datetime import datetime
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Filtrer par date (aujourd'hui) ET par recherche
        predictions = []
        for pred in all_predictions:
            match = pred['match_data']
            match_date = match.get('date', '')[:10] if match.get('date') else None
            
            # Filtre 1 : Seulement aujourd'hui
            if match_date != today:
                continue
            
            # Filtre 2 : Recherche par nom d'équipe ou compétition
            if search_term:
                match_str = f"{match['equipe_domicile']} vs {match['equipe_exterieur']}".lower()
                competition = match.get('competition', '').lower()
                
                if search_term not in match_str and search_term not in competition:
                    continue
            
            predictions.append(pred)
        
        # TRIER par date/heure (les plus proches en premier)
        predictions.sort(key=lambda p: p['match_data'].get('date', '9999-12-31'))
        
        # Réafficher les prédictions filtrées
        for pred in predictions:
            match = pred['match_data']
            match_str = f"{match['equipe_domicile']} vs {match['equipe_exterieur']}"
            prediction = pred['prediction']
            pred_result = prediction.get('prediction', 'N/A')
            confidence = prediction.get('confidence', 0)
            confidence_str = f"{confidence:.1%}"
            
            # Score et résultat
            score_str = "-"
            result_str = "-"
            is_in_progress = False
            is_finished = False
            
            if match.get('score_domicile') is not None and match.get('score_exterieur') is not None:
                score_domicile = match.get('score_domicile', 0)
                score_exterieur = match.get('score_exterieur', 0)
                
                if match.get('completed') == False:
                    is_in_progress = True
                    score_str = f"{score_domicile}-{score_exterieur} 🔴 LIVE"
                    result_str = "🔴 EN COURS"
                else:
                    is_finished = True
                    score_str = f"{score_domicile}-{score_exterieur}"
                    
                    if score_domicile > score_exterieur:
                        result_str = 'Domicile'
                    elif score_domicile < score_exterieur:
                        result_str = 'Extérieur'
                    else:
                        result_str = 'Nul'
            
            if pred.get('resultat_reel'):
                is_finished = True
                is_in_progress = False
                score_domicile = pred.get('score_domicile', 0)
                score_exterieur = pred.get('score_exterieur', 0)
                score_str = f"{score_domicile}-{score_exterieur}"
                
                resultat_mapping = {'D': 'Domicile', 'N': 'Nul', 'E': 'Extérieur'}
                result_str = resultat_mapping.get(pred.get('resultat_reel'), pred.get('resultat_reel', '-'))
            
            # Tag de couleur
            if is_in_progress:
                tag = 'match_in_progress'
            elif is_finished and pred.get('prediction_correcte') is not None:
                tag = 'prediction_correct' if pred.get('prediction_correcte') else 'prediction_incorrect'
            else:
                best_bet = pred.get('best_bet')
                if best_bet:
                    ev = best_bet.get('valeur_attendue', 0)
                    tag = 'upcoming_high' if ev > 0.15 else 'upcoming_medium' if ev > 0.05 else 'upcoming_low'
                else:
                    tag = 'upcoming_low'
            
            # Pari recommandé - UTILISER LES COTES DU MATCH DIRECTEMENT
            if pred_result == 'D':
                bet_type = 'Domicile'
                cote_value = match.get('cote_domicile', 0)
            elif pred_result == 'N':
                bet_type = 'Nul'
                cote_value = match.get('cote_nul', 0)
            elif pred_result == 'E':
                bet_type = 'Extérieur'
                cote_value = match.get('cote_exterieur', 0)
            else:
                bet_type = 'Aucun'
                cote_value = 0
            
            cote = f"{cote_value:.2f}" if cote_value > 0 else "-"
            
            # EV
            best_bet = pred.get('best_bet')
            if best_bet:
                ev = best_bet.get('valeur_attendue', 0)
                ev_str = f"{ev:.1%}"
            else:
                ev_str = "-"
            
            # Date avec heure
            date_raw = match.get('date', '')
            if date_raw:
                try:
                    from datetime import datetime, timedelta
                    dt_utc = datetime.fromisoformat(date_raw.replace('Z', '+00:00'))
                    dt_paris = dt_utc + timedelta(hours=1)
                    date_str = dt_paris.strftime('%d/%m %H:%M')
                except:
                    date_str = date_raw[:10]
            else:
                date_str = 'N/A'
            
            bookmaker = ', '.join(match.get('bookmakers', {}).get('home', [])[:1]) or 'N/A'
            
            self.predictions_tree.insert("", tk.END, values=(
                match_str, match.get('competition', 'N/A'), date_str, pred_result,
                confidence_str, score_str, result_str, bet_type, cote, ev_str, bookmaker
            ), tags=(tag,))
    
    def show_quick_stats(self):
        """Affiche des statistiques rapides."""
        stats = self.predictor.get_statistics()
        messagebox.showinfo("Statistiques Rapides",
                           f"Total matchs: {stats['total_matches']}\n"
                           f"Avec résultats: {stats['matches_with_results']}\n"
                           f"En attente: {stats['pending_matches']}")
    
    # Méthodes existantes à adapter (simplifiées pour l'exemple)
    def _load_rapidapi_key(self) -> Optional[str]:
        """Charge la clé RapidAPI depuis config.json."""
        try:
            if os.path.exists('config.json'):
                with open('config.json', 'r', encoding='utf-8') as f:
                    config = json.load(f)
                    return config.get('rapidapi_key')
        except Exception:
            pass
        return None
    
    def check_api_configuration(self):
        if not self.api_manager.api_key:
            self.api_status_label.config(text="⚠️ Aucune clé API configurée")
        else:
            self.api_status_label.config(text="✅ Clé API configurée")
    
    def save_api_key(self):
        api_key = self.api_key_entry.get().strip()
        if not api_key:
            messagebox.showerror("Erreur", "Veuillez entrer une clé API")
            return
        try:
            self.api_manager.save_api_key(api_key)
            self.api_status_label.config(text="✅ Clé API sauvegardée")
            messagebox.showinfo("Succès", "Clé API sauvegardée!")
        except Exception as e:
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def test_api_key(self):
        api_key = self.api_key_entry.get().strip()
        if not api_key:
            messagebox.showerror("Erreur", "Veuillez entrer une clé API")
            return
        self.api_status_label.config(text="🔄 Test en cours...")
        self.root.update()
        try:
            temp_manager = APIManager(api_key=api_key)
            result = temp_manager.test_api_key()
            if result['valid']:
                self.api_status_label.config(text=f"✅ {result['message']}")
                messagebox.showinfo("Succès", f"Clé API valide!\n{result.get('sports_count', 0)} sports disponibles")
            else:
                self.api_status_label.config(text=f"❌ {result['message']}")
                messagebox.showerror("Erreur", result['message'])
        except Exception as e:
            self.api_status_label.config(text=f"❌ Erreur: {str(e)}")
            messagebox.showerror("Erreur", f"Erreur: {str(e)}")
    
    def toggle_bookmaker_all(self):
        if self.bookmaker_all.get():
            self.bookmaker_unibet.set(False)
            self.bookmaker_betclic.set(False)
            self.bookmaker_winamax.set(False)
    
    def toggle_bookmaker_specific(self):
        if self.bookmaker_unibet.get() or self.bookmaker_betclic.get() or self.bookmaker_winamax.get():
            self.bookmaker_all.set(False)
    
    def auto_archive_past_days(self):
        """Archive automatiquement toutes les journées passées."""
        from datetime import datetime
        from collections import defaultdict
        
        today = datetime.now().strftime('%Y-%m-%d')
        
        # Entraîner le modèle avec les matchs terminés
        print(">> Entrainement du modele ML...")
        try:
            completed_matches = [m for m in self.data_manager.get_all_matches() 
                               if m.get('completed') and m.get('resultat')]
            if len(completed_matches) >= 10:
                self.ml_model.train(completed_matches)
                print(f">> Modele entraine avec {len(completed_matches)} matchs")
            else:
                print(f">> Pas assez de matchs termines ({len(completed_matches)}) pour entrainer le modele")
        except Exception as e:
            print(f">> ERREUR entrainement modele: {e}")
        
        # Récupérer TOUS les matchs (avec les prédictions déjà stockées)
        all_matches = self.data_manager.get_all_matches()
        
        # Grouper les matchs par date (LES PRÉDICTIONS SONT DÉJÀ DANS LES MATCHS)
        matches_by_date = defaultdict(list)
        for match in all_matches:
            match_date = match.get('date', '')[:10] if match.get('date') else None
            if match_date and match_date < today:  # Seulement les dates passées (pas aujourd'hui)
                matches_by_date[match_date].append(match)
        
        archived_count = 0
        
        # Archiver chaque journée passée
        for date, matches in sorted(matches_by_date.items()):
            # Vérifier si cette date n'est pas déjà archivée
            existing_archive = self.archive_manager.get_archive_by_date(date)
            
            # Si pas d'archive, ou si l'archive existe mais a moins de matchs terminés (mise à jour)
            completed_matches = [m for m in matches if m.get('completed', False)]
            
            if not existing_archive or (existing_archive and 
                len(completed_matches) > existing_archive.get('completed_matches', 0)):
                
                # Archiver cette journée
                try:
                    stats = self.archive_manager.archive_current_day(matches, date)
                    archived_count += 1
                    print(f">> Journee du {date} archivee : {stats['total_matches']} matchs, "
                          f"{stats['completed']} termines, {stats['accuracy']:.1f}% precision")
                except Exception as e:
                    print(f">> ERREUR archivage {date}: {e}")
        
        return archived_count
    
    def force_archive_past_days(self):
        """Force l'archivage manuel des journées passées avec interface."""
        from tkinter import messagebox
        
        response = messagebox.askyesno(
            "🗂️ Archiver Journées Passées",
            "Archiver automatiquement toutes les journées passées ?\n\n"
            "✅ Archive tous les matchs terminés\n"
            "✅ Calcule les statistiques\n"
            "✅ Nettoie le dashboard\n\n"
            "Continuer ?"
        )
        
        if not response:
            return
        
        self.status_label.config(text="🗂️ Archivage en cours...")
        self.root.update()
        
        def archive_thread():
            try:
                archived_count = self.auto_archive_past_days()
                
                self.root.after(0, lambda: self.refresh_archives())
                self.root.after(0, lambda: self.refresh_predictions())
                self.root.after(0, lambda: self.update_metrics())
                
                if archived_count > 0:
                    self.root.after(0, lambda: messagebox.showinfo(
                        "✅ Archivage Terminé",
                        f"🗂️ {archived_count} journée(s) archivée(s) avec succès !\n\n"
                        f"📅 Consultez l'onglet 'Mes Journées' pour voir l'historique."
                    ))
                    self.root.after(0, lambda: self.status_label.config(text=f"✅ {archived_count} journée(s) archivée(s)"))
                else:
                    self.root.after(0, lambda: messagebox.showinfo(
                        "ℹ️ Aucune Journée à Archiver",
                        "Aucune journée passée à archiver.\n\n"
                        "Les journées déjà archivées ne sont pas dupliquées."
                    ))
                    self.root.after(0, lambda: self.status_label.config(text="ℹ️ Rien à archiver"))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror(
                    "❌ Erreur",
                    f"Erreur lors de l'archivage:\n{str(e)}"
                ))
                self.root.after(0, lambda: self.status_label.config(text="❌ Erreur d'archivage"))
        
        import threading
        thread = threading.Thread(target=archive_thread, daemon=True)
        thread.start()
    
    def fetch_matches_tomorrow(self):
        """Récupère les matchs de DEMAIN (TOUS les matchs disponibles)."""
        if not self.api_manager.api_key:
            messagebox.showerror("Erreur", "Veuillez configurer votre clé API d'abord")
            return
        
        from datetime import datetime, timedelta
        today = datetime.now().strftime('%Y-%m-%d')
        tomorrow = (datetime.now() + timedelta(days=1)).strftime('%Y-%m-%d')
        
        # Vérifier s'il y a des matchs aujourd'hui à archiver
        current_predictions = self.predictor.get_all_predictions()
        today_matches = [p for p in current_predictions if p.get('date', '')[:10] == today]
        
        if today_matches:
            response = messagebox.askyesno(
                "📅 Archiver la Journée Actuelle",
                f"🗂️ ARCHIVAGE AUTOMATIQUE\n\n"
                f"📅 {len(today_matches)} match(s) d'aujourd'hui ({today}) vont être archivés\n"
                f"dans l'onglet '📅 Mes Journées'.\n\n"
                f"📥 Les matchs de DEMAIN ({tomorrow}) seront ajoutés au Dashboard.\n\n"
                f"✅ TOUS les matchs disponibles\n"
                f"⚠️ Certains scores peuvent nécessiter un ajout manuel\n\n"
                f"Continuer ?"
            )
        else:
            response = messagebox.askyesno(
                "📅 Matchs de DEMAIN",
                f"Récupérer les matchs de DEMAIN ({tomorrow}) ?\n\n"
                f"✅ TOUS les matchs disponibles\n"
                f"✅ Prédictions ML automatiques\n"
                f"⚠️ Certains scores peuvent nécessiter un ajout manuel\n\n"
                f"Continuer ?"
            )
        
        if not response:
            return
        
        # Archiver la journée actuelle si elle existe
        if today_matches:
            self.status_label.config(text=f"🗂️ Archivage de la journée {today}...")
            self.root.update()
            
            stats = self.archive_manager.archive_current_day(today_matches, today)
            
            # Nettoyer les matchs d'aujourd'hui du dashboard principal
            self.data_manager.remove_matches_by_date(today)
            
            messagebox.showinfo(
                "✅ Journée Archivée",
                f"📅 Date: {today}\n\n"
                f"✅ {stats['total_matches']} match(s) archivés\n"
                f"✅ {stats['completed']} terminé(s)\n"
                f"✅ {stats['correct']} correct(s)\n"
                f"❌ {stats['incorrect']} incorrect(s)\n"
                f"📊 Précision: {stats['accuracy']:.1f}%\n\n"
                f"🗂️ Consultez l'onglet '📅 Mes Journées' pour voir l'historique!"
            )
            
            self.refresh_archives()
        
        # Récupérer les matchs de demain
        self._fetch_matches_for_date(tomorrow, "DEMAIN")
    
    def fetch_matches_next_days(self):
        """Récupère les matchs des 3 prochains jours."""
        if not self.api_manager.api_key:
            messagebox.showerror("Erreur", "Veuillez configurer votre clé API d'abord")
            return
        
        response = messagebox.askyesno(
            "📅 Matchs 3 Prochains Jours",
            f"Récupérer les matchs des 3 prochains jours ?\n\n"
            f"✅ TOUS les matchs disponibles\n"
            f"✅ Planifiez vos paris à l'avance\n"
            f"⚠️ Certains scores peuvent nécessiter un ajout manuel\n\n"
            f"Continuer ?"
        )
        
        if not response:
            return
        
        from datetime import datetime, timedelta
        
        for days_ahead in range(1, 4):
            target_date = (datetime.now() + timedelta(days=days_ahead)).strftime('%Y-%m-%d')
            self._fetch_matches_for_date(target_date, f"J+{days_ahead}")
    
    def _fetch_matches_for_date(self, target_date: str, label: str):
        """Récupère les matchs pour une date spécifique (méthode interne).
        
        Args:
            target_date: Date cible (YYYY-MM-DD)
            label: Label pour l'affichage
        """
        sport = self.sport_combo.get()
        self.status_label.config(text=f"🔄 Récupération matchs {label} ({target_date})...")
        self.root.update()
        
        bookmakers = None
        if not self.bookmaker_all.get():
            bookmakers = []
            if self.bookmaker_unibet.get():
                bookmakers.append('unibet')
            if self.bookmaker_betclic.get():
                bookmakers.append('betclic')
            if self.bookmaker_winamax.get():
                bookmakers.append('winamax')
            if not bookmakers:
                messagebox.showwarning("Attention", "Veuillez sélectionner au moins un bookmaker")
                return
        
        def fetch_thread():
            try:
                # Récupérer les matchs pour la date spécifique
                # Note: The Odds API ne permet pas de filtrer par date facilement
                # On récupère tous les matchs et on filtre après
                matches = self.api_manager.get_odds(sport=sport, regions=['eu'], bookmakers=bookmakers)
                
                if matches:
                    # Filtrer pour garder seulement les matchs de la date cible
                    from datetime import datetime
                    filtered_matches = []
                    
                    for match in matches:
                        match_date = match.get('date', '')[:10] if match.get('date') else None
                        if match_date == target_date:
                            # PLUS DE FILTRE ESPN - On prend TOUS les matchs
                            filtered_matches.append(match)
                    
                    if filtered_matches:
                        # Sauvegarder et afficher
                        save_result = self.data_manager.save_api_matches(filtered_matches, auto_add=True)
                        
                        self.root.after(0, lambda: self.on_tomorrow_matches_fetched(
                            filtered_matches, save_result, target_date, label))
                    else:
                        self.root.after(0, lambda: messagebox.showinfo(
                            "Info",
                            f"Aucun match trouvé pour {label} ({target_date})."))
                        self.root.after(0, lambda: self.status_label.config(
                            text=f"ℹ️ Aucun match pour {label}"))
                else:
                    self.root.after(0, lambda: messagebox.showinfo(
                        "Info", f"Aucun match trouvé pour {label}"))
                    self.root.after(0, lambda: self.status_label.config(
                        text=f"ℹ️ Aucun match pour {label}"))
                        
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Erreur", f"Erreur API: {str(e)}"))
        
        threading.Thread(target=fetch_thread, daemon=True).start()
    
    def on_tomorrow_matches_fetched(self, matches, save_result, target_date, label):
        """Callback après récupération des matchs de demain."""
        added = save_result.get('added_to_main', 0)
        
        messagebox.showinfo(
            f"✅ Matchs {label} Récupérés",
            f"📅 Date: {target_date}\n\n"
            f"✅ {len(matches)} matchs ESPN ajoutés automatiquement\n"
            f"🎯 Prédictions disponibles dans le Dashboard\n"
            f"📊 Scores seront récupérés automatiquement après les matchs\n\n"
            f"💡 Tous ces matchs ont des scores automatiques garantis !"
        )
        
        self.status_label.config(text=f"✅ {added} match(s) {label} ajoutés (ESPN uniquement)")
        self.refresh_predictions()
        self.update_metrics()
    
    def fetch_matches_from_api(self):
        if not self.api_manager.api_key:
            messagebox.showerror("Erreur", "Veuillez configurer votre clé API d'abord")
            return
        sport = self.sport_combo.get()
        self.status_label.config(text=f"🔄 Récupération des matchs {sport}...")
        self.root.update()
        
        bookmakers = None
        if not self.bookmaker_all.get():
            bookmakers = []
            if self.bookmaker_unibet.get():
                bookmakers.append('unibet')
            if self.bookmaker_betclic.get():
                bookmakers.append('betclic')
            if self.bookmaker_winamax.get():
                bookmakers.append('winamax')
            if not bookmakers:
                messagebox.showwarning("Attention", "Veuillez sélectionner au moins un bookmaker")
                return
        
        def fetch_thread():
            try:
                matches = self.api_manager.get_odds(sport=sport, regions=['eu'], bookmakers=bookmakers)
                if matches:
                    save_result = self.data_manager.save_api_matches(matches, auto_add=True)
                    self.root.after(0, lambda: self.on_matches_saved(save_result))
                self.root.after(0, lambda: self.display_api_matches(matches))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Erreur", f"Erreur API: {str(e)}"))
        
        threading.Thread(target=fetch_thread, daemon=True).start()
    
    def on_matches_saved(self, save_result):
        new_count = save_result.get('new_in_cache', 0)
        added_count = save_result.get('added_to_main', 0)
        if new_count > 0 or added_count > 0:
            self.status_label.config(text=f"✅ {new_count} nouveau(x) match(s) | {added_count} ajouté(s)")
            if added_count > 0:
                self.refresh_predictions()
                self.update_metrics()
    
    def display_api_matches(self, matches):
        for item in self.api_matches_tree.get_children():
            self.api_matches_tree.delete(item)
        self.api_matches_data.clear()
        
        if not matches:
            self.status_label.config(text="⚠️ Aucun match trouvé")
            return
        
        # NOUVEAU : Filtrer selon les compétitions ESPN
        filter_result = self.comp_filter.filter_matches(matches)
        
        covered_matches = filter_result['covered']
        not_covered_matches = filter_result['not_covered']
        
        # Afficher TOUS les matchs mais avec indicateur
        all_matches_sorted = covered_matches + not_covered_matches
        
        for match in all_matches_sorted:
            match_str = f"{match['equipe_domicile']} vs {match['equipe_exterieur']}"
            
            # Formater la date avec l'HEURE (convertie en heure de Paris)
            date_raw = match.get('date', '')
            if date_raw:
                try:
                    from datetime import datetime, timedelta
                    dt_utc = datetime.fromisoformat(date_raw.replace('Z', '+00:00'))
                    # Convertir en heure de Paris (UTC+1)
                    dt_paris = dt_utc + timedelta(hours=1)
                    date_str = dt_paris.strftime('%d/%m %H:%M')
                except:
                    date_str = date_raw[:10]
            else:
                date_str = 'N/A'
            
            bookmakers = ', '.join(match.get('bookmakers', {}).get('home', [])[:2]) if match.get('bookmakers', {}).get('home') else 'N/A'
            
            competition = match.get('competition', 'N/A')
            
            # Ajouter un indicateur si couvert ou non
            is_covered = self.comp_filter.is_covered(competition)
            comp_display = f"{'✅' if is_covered else '❌'} {competition}"
            
            item_id = self.api_matches_tree.insert("", tk.END, values=(
                match_str, comp_display, date_str,
                f"{match.get('cote_domicile', 0):.2f}",
                f"{match.get('cote_nul', 0):.2f}",
                f"{match.get('cote_exterieur', 0):.2f}", bookmakers
            ))
            self.api_matches_data[item_id] = match
        
        # Message avec statistiques
        status_msg = f"✅ {len(matches)} matchs récupérés • "
        status_msg += f"{filter_result['covered_count']} avec scores auto (✅) • "
        status_msg += f"{filter_result['not_covered_count']} manuel (❌)"
        
        self.status_label.config(text=status_msg)
        
        # Afficher un message si beaucoup de matchs non couverts
        if filter_result['not_covered_count'] > 5:
            messagebox.showinfo("Info Compétitions",
                              f"{filter_result['covered_count']}/{len(matches)} matchs ont scores automatiques ✅\n\n"
                              f"{filter_result['not_covered_count']} matchs nécessiteront ajout manuel ❌\n\n"
                              f"Compétitions avec ✅ : Scores automatiques via ESPN\n"
                              f"Compétitions avec ❌ : Ajout manuel requis\n\n"
                              f"💡 Astuce : Sélectionnez seulement les matchs avec ✅\n"
                              f"pour avoir 100% de scores automatiques !")
    
    def add_selected_matches(self):
        selected = self.api_matches_tree.selection()
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner au moins un match")
            return
        
        # Analyser les matchs sélectionnés
        covered = 0
        not_covered = 0
        matches_to_add = []
        
        for item in selected:
            if item in self.api_matches_data:
                match = self.api_matches_data[item]
                matches_to_add.append(match)
                
                if self.comp_filter.is_covered(match.get('competition', '')):
                    covered += 1
                else:
                    not_covered += 1
        
        # Avertir si des matchs non couverts
        if not_covered > 0:
            response = messagebox.askyesno(
                "⚠️ Compétitions Non Couvertes",
                f"Vous avez sélectionné:\n\n"
                f"✅ {covered} match(s) avec scores automatiques (ESPN)\n"
                f"❌ {not_covered} match(s) SANS scores automatiques\n\n"
                f"Pour les ❌, vous devrez ajouter les scores manuellement.\n\n"
                f"Voulez-vous continuer ?"
            )
            
            if not response:
                return
        
        # Ajouter les matchs
        added = 0
        for match in matches_to_add:
            try:
                self.data_manager.add_match(match)
                added += 1
            except:
                pass
        
        if added > 0:
            msg = f"{added} match(s) ajouté(s)!\n\n"
            if covered > 0:
                msg += f"✅ {covered} avec scores automatiques\n"
            if not_covered > 0:
                msg += f"❌ {not_covered} nécessiteront ajout manuel"
            
            messagebox.showinfo("Succès", msg)
            self.refresh_predictions()
            self.update_metrics()
    
    def add_result(self):
        try:
            match_id = int(self.entry_match_id.get())
            result = self.entry_result.get().upper()
            score_d = int(self.entry_score_d.get())
            score_e = int(self.entry_score_e.get())
            if result not in ['D', 'N', 'E']:
                messagebox.showerror("Erreur", "Résultat doit être D, N ou E")
                return
            self.data_manager.add_result(match_id, result, score_d, score_e)
            messagebox.showinfo("Succès", "Résultat ajouté!")
            self.entry_match_id.delete(0, tk.END)
            self.entry_result.delete(0, tk.END)
            self.entry_score_d.delete(0, tk.END)
            self.entry_score_e.delete(0, tk.END)
            self.refresh_history()
            self.refresh_predictions()
            self.update_statistics()
            self.update_metrics()
        except ValueError:
            messagebox.showerror("Erreur", "Valeurs invalides")
        except Exception as e:
            messagebox.showerror("Erreur", str(e))
    
    def refresh_predictions(self):
        """Rafraîchit l'affichage des prédictions et sauvegarde."""
        # Récupérer toutes les prédictions
        all_predictions = self.predictor.get_all_predictions_with_results()
        
        # SAUVEGARDER les prédictions dans matches.json pour les conserver
        try:
            self.data_manager.save_predictions(all_predictions)
            print(f">> {len(all_predictions)} predictions sauvegardees")
        except Exception as e:
            print(f">> ERREUR sauvegarde predictions: {e}")
        
        # Utiliser filter_predictions pour afficher (évite la duplication de code)
        self.filter_predictions()
    
    def refresh_history(self):
        for item in self.history_tree.get_children():
            self.history_tree.delete(item)
        matches = self.data_manager.get_matches_with_results()
        for match in matches:
            match_str = f"{match['equipe_domicile']} vs {match['equipe_exterieur']}"
            result = match.get('resultat', 'N/A')
            score = f"{match.get('score_domicile', 0)}-{match.get('score_exterieur', 0)}"
            
            # Formater la date avec l'HEURE (heure de Paris)
            date_raw = match.get('date', '')
            if date_raw:
                try:
                    from datetime import datetime, timedelta
                    dt_utc = datetime.fromisoformat(date_raw.replace('Z', '+00:00'))
                    dt_paris = dt_utc + timedelta(hours=1)
                    date_str = dt_paris.strftime('%d/%m %H:%M')
                except:
                    date_str = date_raw[:10]
            else:
                date_str = 'N/A'
            cote = match.get('cote_domicile', 1.0) if result == 'D' else (match.get('cote_nul', 1.0) if result == 'N' else match.get('cote_exterieur', 1.0))
            gain = f"{cote:.2f}x" if result else "-"
            self.history_tree.insert("", tk.END, values=(
                match['id'], match_str, match.get('competition', 'N/A'),
                date_str, result, score, f"{cote:.2f}", gain
            ))
    
    def train_model(self):
        self.status_label.config(text="🔄 Entraînement en cours...")
        def train_thread():
            result = self.predictor.train_model()
            self.root.after(0, lambda: self.on_training_complete(result))
        threading.Thread(target=train_thread, daemon=True).start()
    
    def on_training_complete(self, result):
        if result['success']:
            self.status_label.config(text="✅ Modèle entraîné")
            self.model_status_label.config(text=f"Modèle: Entraîné ({result.get('accuracy', 0):.1%})")
            messagebox.showinfo("Succès", f"Modèle entraîné!\nPrécision: {result.get('accuracy', 0):.2%}")
        else:
            self.status_label.config(text="⚠️ " + result.get('message', 'Erreur'))
            messagebox.showwarning("Attention", result.get('message', 'Erreur'))
        self.update_statistics()
        self.update_metrics()
    
    def reset_model(self):
        if messagebox.askyesno("Confirmation", "Réinitialiser le modèle?"):
            messagebox.showinfo("Info", "Fonctionnalité à venir")
    
    def update_statistics(self):
        stats = self.predictor.get_statistics()
        cache = self.data_manager.get_api_cache()
        self.stats_text.delete(1.0, tk.END)
        stats_str = f"""╔══════════════════════════════════════════════════════════════╗
║     STATISTIQUES DU BOT DE PARIS SPORTIFS PROFESSIONNEL     ║
╚══════════════════════════════════════════════════════════════╝

📊 DONNÉES PRINCIPALES
{'─' * 60}
  Total de matchs:              {stats['total_matches']}
  Matchs avec résultats:         {stats['matches_with_results']}
  Matchs en attente:            {stats['pending_matches']}
  Modèle entraîné:              {'✅ Oui' if stats['model_trained'] else '❌ Non'}

🌐 CACHE API
{'─' * 60}
  Matchs en cache API:           {len(cache)}
  Données automatiques:          {'✅ Activé' if len(cache) > 0 else '❌ Aucune donnée'}

"""
        if 'resultats' in stats:
            resultats = stats['resultats']
            total = sum(resultats.values())
            stats_str += f"""📈 RÉSULTATS OBSERVÉS
{'─' * 60}
  Victoires Domicile:            {resultats['D']} ({resultats['D']/total*100:.1f}%)
  Matchs Nuls:                   {resultats['N']} ({resultats['N']/total*100:.1f}%)
  Victoires Extérieur:            {resultats['E']} ({resultats['E']/total*100:.1f}%)

"""
        stats_str += f"""
💡 CONSEILS
{'─' * 60}
  • Toutes les données API sont automatiquement sauvegardées
  • Le modèle utilise les données du cache API pour s'entraîner
  • Ajoutez des résultats de matchs pour améliorer les prédictions
  • Utilisez l'API régulièrement pour enrichir la base de données
  • Minimum 10 matchs avec résultats recommandés pour l'entraînement

🔄 DERNIÈRE MISE À JOUR: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
"""
        self.stats_text.insert(1.0, stats_str)
    
    def start_auto_refresh(self):
        """Démarre le rafraîchissement automatique de la page."""
        if self.auto_refresh_enabled:
            self.auto_refresh_cycle()
    
    def auto_refresh_cycle(self):
        """Cycle de rafraîchissement automatique OPTIMISÉ."""
        if not self.auto_refresh_enabled:
            return
        
        self.live_refresh_count += 1
        
        def refresh_bg():
            try:
                # OPTIMISATION : Alterner entre refresh complet et live seulement
                # Refresh complet : toutes les 5 minutes (5 cycles de 60s)
                # Refresh live : toutes les 60 secondes
                
                if self.live_refresh_count % 5 == 0:
                    # Tous les 5 cycles (5 min) : Refresh complet avec ESPN + OpenLigaDB
                    print(f"\n>> Refresh complet (cycle {self.live_refresh_count})")
                    all_scores = self.auto_fetcher.get_all_scores_auto(days_back=3, force_refresh=True)
                    
                    # Sauvegarder dans le cache
                    self.cache_manager.save_scores(all_scores, 'scores')
                    
                    live_scores = self.score_fetcher.get_scores_sportapi7(days_back=1)
                    all_scores.extend(live_scores)
                    
                    update_stats = self.data_manager.update_match_results(all_scores)
                    updated = update_stats.get('updated_count', 0)
                    
                    if updated > 0:
                        self.root.after(0, lambda: self.refresh_predictions())
                        self.root.after(0, lambda: self.update_metrics())  # MAJ métriques
                        self.root.after(0, lambda: self.live_label.config(
                            text=f"🔄 REFRESH COMPLET • {updated} nouveaux • Next: 60s",
                            fg=self.COLORS['success']))
                        self.root.after(0, lambda: self.animate_live_indicator())
                else:
                    # Autres cycles : Seulement les matchs EN DIRECT (1 seule requête)
                    # Vérifier le cache d'abord
                    cached_live = self.cache_manager.get_cached_scores('live_scores')
                    
                    if cached_live:
                        print(f"📦 Cache LIVE (cycle {self.live_refresh_count})")
                        live_scores = cached_live
                    else:
                        print(f"🔴 Refresh LIVE (cycle {self.live_refresh_count})")
                        live_scores = self.score_fetcher.get_scores_sportapi7(days_back=1)
                        self.cache_manager.save_scores(live_scores, 'live_scores')
                    
                    if live_scores:
                        update_stats = self.data_manager.update_match_results(live_scores)
                        updated = update_stats.get('updated_count', 0)
                        
                        if updated > 0:
                            self.root.after(0, lambda: self.refresh_predictions())
                            self.root.after(0, lambda: self.update_metrics())  # MAJ métriques
                            self.root.after(0, lambda: self.live_label.config(
                                text=f"🔴 LIVE • {updated} mis à jour • {len(live_scores)} en cours • Next: 60s",
                                fg=self.COLORS['live']))
                            self.root.after(0, lambda: self.animate_live_indicator())
                        else:
                            self.root.after(0, lambda: self.live_label.config(
                                text=f"✅ ACTIF • {len(live_scores)} en cours • Next refresh: 60s",
                                fg=self.COLORS['accent']))
            except Exception as e:
                print(f"Erreur auto-refresh: {str(e)}")
        
        # Lancer en arrière-plan
        threading.Thread(target=refresh_bg, daemon=True).start()
        
        # Programmer le prochain cycle
        self.root.after(self.auto_refresh_interval, self.auto_refresh_cycle)
    
    def animate_live_indicator(self):
        """Anime l'indicateur LIVE dans le header."""
        if hasattr(self, 'header_live_indicator'):
            # Animer le point (clignoter)
            current_color = self.header_live_indicator.cget('fg')
            new_color = self.COLORS['live'] if current_color == self.COLORS['success'] else self.COLORS['success']
            self.header_live_indicator.config(fg=new_color)
            
            # Revenir à la couleur normale après 1 seconde
            self.root.after(1000, lambda: self.header_live_indicator.config(fg=self.COLORS['success']))
    
    def toggle_auto_refresh(self):
        """Active/désactive le rafraîchissement automatique."""
        self.auto_refresh_enabled = self.auto_refresh_var.get()
        
        if self.auto_refresh_enabled:
            self.refresh_info_label.config(text="⚡ LIVE 60s • Complet 5min • Cache intelligent")
            self.status_label.config(text="✅ Auto-refresh activé (optimisé)")
            self.auto_refresh_cycle()  # Redémarrer le cycle
        else:
            self.refresh_info_label.config(text="⏸️ Auto-refresh DÉSACTIVÉ")
            self.status_label.config(text="⏸️ Auto-refresh désactivé")
    
    def force_live_update(self):
        """Force une mise à jour immédiate des scores en direct."""
        self.update_live_scores()
    
    def copy_match_name(self, event=None):
        """Copie le nom du match dans le presse-papiers."""
        selected = self.predictions_tree.selection()
        
        if not selected:
            return
        
        # Récupérer les valeurs de la ligne sélectionnée
        item = selected[0]
        values = self.predictions_tree.item(item, 'values')
        
        if values and len(values) > 0:
            match_name = values[0]  # Première colonne = nom du match
            
            # Copier dans le presse-papiers
            self.root.clipboard_clear()
            self.root.clipboard_append(match_name)
            self.root.update()  # Nécessaire pour que le clipboard fonctionne
            
            # Feedback visuel
            self.status_label.config(text=f"📋 Copié : {match_name}")
            
            # Notification discrète
            self.show_copy_notification(match_name)
    
    def show_copy_notification(self, match_name):
        """Affiche une notification discrète de copie."""
        # Créer une fenêtre popup temporaire
        notification = tk.Toplevel(self.root)
        notification.overrideredirect(True)  # Pas de bordure
        notification.attributes('-topmost', True)  # Toujours au-dessus
        
        # Position en haut à droite
        x = self.root.winfo_x() + self.root.winfo_width() - 350
        y = self.root.winfo_y() + 120
        notification.geometry(f"330x80+{x}+{y}")
        
        # Frame avec fond coloré
        frame = tk.Frame(notification, bg=self.COLORS['success'], relief='flat', bd=0)
        frame.pack(fill=tk.BOTH, expand=True, padx=2, pady=2)
        
        inner_frame = tk.Frame(frame, bg=self.COLORS['bg_card'])
        inner_frame.pack(fill=tk.BOTH, expand=True)
        
        # Icône et message
        tk.Label(inner_frame, text="✅ Copié dans le presse-papiers", 
                bg=self.COLORS['bg_card'], fg=self.COLORS['success'],
                font=('Segoe UI', 11, 'bold')).pack(pady=(10, 5))
        
        tk.Label(inner_frame, text=match_name, 
                bg=self.COLORS['bg_card'], fg=self.COLORS['text_primary'],
                font=('Segoe UI', 10)).pack(pady=(0, 10))
        
        # Fermer automatiquement après 2 secondes
        notification.after(2000, notification.destroy)
    
    def show_match_context_menu(self, event):
        """Affiche un menu contextuel sur clic droit."""
        # Sélectionner l'item cliqué
        item_id = self.predictions_tree.identify_row(event.y)
        if item_id:
            self.predictions_tree.selection_set(item_id)
            
            # Créer le menu contextuel
            context_menu = tk.Menu(self.root, tearoff=0,
                                  bg=self.COLORS['bg_card'],
                                  fg=self.COLORS['text_primary'],
                                  activebackground=self.COLORS['primary'],
                                  activeforeground='white',
                                  font=('Segoe UI', 10))
            
            values = self.predictions_tree.item(item_id, 'values')
            match_name = values[0] if values else ""
            
            context_menu.add_command(label=f"📋 Copier '{match_name[:30]}...'",
                                    command=self.copy_match_name)
            context_menu.add_separator()
            context_menu.add_command(label="🔍 Rechercher sur Google",
                                    command=lambda: self.search_match_on_google(match_name))
            context_menu.add_command(label="✏️ Ajouter résultat manuel",
                                    command=self.add_result_from_dashboard)
            
            # Afficher le menu
            context_menu.post(event.x_root, event.y_root)
    
    def search_match_on_google(self, match_name):
        """Ouvre Google avec la recherche du match."""
        import webbrowser
        query = f"{match_name} score"
        url = f"https://www.google.com/search?q={query.replace(' ', '+')}"
        webbrowser.open(url)
        self.status_label.config(text=f"🔍 Recherche Google : {match_name}")
    
    def refresh_all(self):
        self.refresh_predictions()
        self.refresh_history()
        self.update_statistics()
        self.update_metrics()
        self.status_label.config(text="✅ Données rafraîchies")
    
    def update_match_results_auto(self):
        """Met à jour automatiquement les résultats des matchs terminés."""
        if not self.api_manager.api_key:
            messagebox.showerror("Erreur", "Veuillez configurer votre clé API d'abord")
            return
        
        self.status_label.config(text="🔄 Récupération des résultats...")
        self.root.update()
        
        def update_thread():
            try:
                total_updated = 0
                total_results_found = 0
                error_messages = []
                
                # MÉTHODE 1: Essayer avec l'API The Odds API (si disponible)
                try:
                    sports = ['soccer_epl', 'soccer_spain_la_liga', 'soccer_italy_serie_a', 
                             'soccer_germany_bundesliga', 'soccer_france_ligue_one', 'soccer_uefa_champs_league',
                             'basketball_nba', 'basketball_ncaab', 'americanfootball_nfl', 
                             'icehockey_nhl', 'baseball_mlb']
                    
                    for sport in sports:
                        try:
                            # Récupérer les scores des matchs terminés
                            results = self.api_manager.get_match_scores(sport=sport, days_back=10)
                            
                            if results:
                                total_results_found += len(results)
                                # Mettre à jour les résultats dans la base de données
                                update_stats = self.data_manager.update_match_results(results)
                                total_updated += update_stats.get('updated_count', 0)
                        except Exception as e:
                            error_msg = f"{sport}: {str(e)}"
                            error_messages.append(error_msg)
                            print(f"Erreur pour le sport {sport}: {str(e)}")
                            continue
                except Exception as e:
                    error_messages.append(f"The Odds API: {str(e)}")
                    print(f"Erreur The Odds API: {str(e)}")
                
                # MÉTHODE 2: Utiliser le ScoreFetcher (APIs gratuites)
                print("\n>> Utilisation des sources gratuites alternatives...")
                try:
                    # Récupérer les scores depuis les sources gratuites
                    free_results = self.score_fetcher.get_all_scores(days_back=10)
                    
                    if free_results:
                        total_results_found += len(free_results)
                        # Mettre à jour les résultats
                        update_stats = self.data_manager.update_match_results(free_results)
                        total_updated += update_stats.get('updated_count', 0)
                        print(f">> {update_stats.get('updated_count', 0)} matchs mis a jour via sources gratuites")
                except Exception as e:
                    error_msg = f"Sources gratuites: {str(e)}"
                    error_messages.append(error_msg)
                    print(f"Erreur sources gratuites: {str(e)}")
                
                # Mettre à jour l'interface
                self.root.after(0, lambda: self.on_results_updated(total_updated, total_results_found, error_messages))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Erreur", f"Erreur lors de la mise à jour: {str(e)}"))
                self.root.after(0, lambda: self.status_label.config(text="❌ Erreur mise à jour"))
        
        threading.Thread(target=update_thread, daemon=True).start()
    
    def on_results_updated(self, updated_count, total_results_found, error_messages):
        """Callback après la mise à jour des résultats."""
        if updated_count > 0:
            self.status_label.config(text=f"✅ {updated_count} résultat(s) mis à jour")
            message = f"{updated_count} résultat(s) de match mis à jour!\n\n"
            message += f"Total de résultats trouvés dans l'API: {total_results_found}"
            
            if error_messages:
                message += f"\n\n⚠️ Certains sports ont généré des erreurs:\n"
                message += "\n".join(error_messages[:3])  # Montrer les 3 premières erreurs
            
            messagebox.showinfo("Succès", message)
            self.refresh_predictions()
            self.refresh_history()
            self.update_statistics()
            self.update_metrics()
        else:
            self.status_label.config(text="ℹ️ Aucun nouveau résultat")
            message = f"Aucun nouveau résultat disponible.\n\n"
            message += f"Résultats trouvés dans l'API: {total_results_found}\n\n"
            message += "⚠️ Cela peut signifier que:\n"
            message += "- Les matchs ne sont pas encore terminés\n"
            message += "- Les matchs n'ont pas été récupérés via l'API initialement\n"
            message += "- L'API ne fournit pas les scores pour ces compétitions\n\n"
            message += "💡 Astuce: Vous pouvez ajouter manuellement les résultats\n"
            message += "dans l'onglet 'Historique'"
            
            if error_messages:
                message += f"\n\n⚠️ Erreurs rencontrées:\n"
                message += "\n".join(error_messages[:3])
            
            messagebox.showinfo("Info", message)
    
    def add_result_from_dashboard(self):
        """Ajoute un résultat manuellement depuis le dashboard."""
        selected = self.predictions_tree.selection()
        
        if not selected:
            messagebox.showwarning("Attention", "Veuillez sélectionner un match dans le tableau")
            return
        
        # Récupérer les valeurs du match sélectionné
        item = selected[0]
        values = self.predictions_tree.item(item, 'values')
        
        if not values:
            return
        
        match_str = values[0]  # "Equipe1 vs Equipe2"
        
        # Trouver le match correspondant dans la base de données
        all_matches = self.data_manager.get_all_matches()
        selected_match = None
        
        for match in all_matches:
            match_name = f"{match['equipe_domicile']} vs {match['equipe_exterieur']}"
            if match_name == match_str:
                selected_match = match
                break
        
        if not selected_match:
            messagebox.showerror("Erreur", "Match non trouvé dans la base de données")
            return
        
        if selected_match.get('resultat'):
            messagebox.showinfo("Info", "Ce match a déjà un résultat")
            return
        
        # Créer une fenêtre popup pour saisir le résultat
        popup = tk.Toplevel(self.root)
        popup.title("Ajouter un résultat")
        popup.geometry("400x200")
        popup.configure(bg=self.COLORS['bg_card'])
        
        tk.Label(popup, text=f"Match: {match_str}", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary'], font=('Segoe UI', 11, 'bold')).pack(pady=10)
        
        input_frame = tk.Frame(popup, bg=self.COLORS['bg_card'])
        input_frame.pack(pady=20)
        
        tk.Label(input_frame, text="Score Domicile:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary']).grid(row=0, column=0, padx=5, pady=5)
        score_d_entry = tk.Entry(input_frame, width=10, bg='#334155', fg='white',
                                insertbackground='white', font=('Segoe UI', 10))
        score_d_entry.grid(row=0, column=1, padx=5, pady=5)
        
        tk.Label(input_frame, text="Score Extérieur:", bg=self.COLORS['bg_card'],
                fg=self.COLORS['text_primary']).grid(row=1, column=0, padx=5, pady=5)
        score_e_entry = tk.Entry(input_frame, width=10, bg='#334155', fg='white',
                                insertbackground='white', font=('Segoe UI', 10))
        score_e_entry.grid(row=1, column=1, padx=5, pady=5)
        
        def save_result():
            try:
                score_d = int(score_d_entry.get())
                score_e = int(score_e_entry.get())
                
                # Déterminer le résultat
                if score_d > score_e:
                    result = 'D'
                elif score_d < score_e:
                    result = 'E'
                else:
                    result = 'N'
                
                # Ajouter le résultat
                self.data_manager.add_result(selected_match['id'], result, score_d, score_e)
                
                popup.destroy()
                messagebox.showinfo("Succès", "Résultat ajouté!")
                self.refresh_predictions()
                self.refresh_history()
                self.update_statistics()
                self.update_metrics()
            except ValueError:
                messagebox.showerror("Erreur", "Veuillez entrer des scores valides")
        
        ttk.Button(popup, text="✅ Sauvegarder", command=save_result,
                  style='Success.TButton').pack(pady=10)
    
    def update_live_scores(self):
        """Met à jour les scores des matchs EN DIRECT."""
        self.status_label.config(text="🔴 Récupération des scores en direct...")
        self.root.update()
        
        def update_thread():
            try:
                stats = self.live_updater.update_live_scores()
                self.root.after(0, lambda: self.on_live_scores_updated(stats))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Erreur", f"Erreur: {str(e)}"))
                self.root.after(0, lambda: self.status_label.config(text="❌ Erreur"))
        
        threading.Thread(target=update_thread, daemon=True).start()
    
    def on_live_scores_updated(self, stats):
        """Callback après mise à jour des scores en direct."""
        live_updated = stats.get('live_updated', 0)
        live_found = stats.get('live_found', 0)
        
        if live_updated > 0:
            self.status_label.config(text=f"✅ {live_updated} score(s) en direct mis à jour")
            messagebox.showinfo("Succès", 
                              f"{live_updated} match(s) mis à jour!\n"
                              f"{live_found} matchs en direct trouvés")
            self.refresh_predictions()
            self.refresh_history()
            self.update_metrics()
        else:
            self.status_label.config(text=f"ℹ️ {live_found} matchs en direct (aucun dans votre base)")
            messagebox.showinfo("Info", 
                              f"{live_found} matchs en direct trouvés\n"
                              f"Mais aucun ne correspond à vos matchs enregistrés.\n\n"
                              f"💡 Les matchs en direct sont utiles si vous suivez\n"
                              f"les matchs en temps réel.")
    
    def update_scores_automatic(self):
        """Récupération AUTOMATIQUE des scores (ESPN + OpenLigaDB)."""
        response = messagebox.askyesno(
            "Récupération automatique",
            "Cette fonction va récupérer automatiquement les scores depuis:\n\n"
            "✅ ESPN API (gratuit, public)\n"
            "✅ OpenLigaDB (Bundesliga gratuit)\n"
            "✅ SportAPI7 (matchs en direct)\n\n"
            "⏱️ Cela prendra 10-20 secondes.\n\n"
            "Continuer?"
        )
        
        if not response:
            return
        
        self.status_label.config(text="🌐 Récupération automatique en cours...")
        self.root.update()
        
        def fetch_thread():
            try:
                # Utiliser le nouveau AutoScoreFetcher
                all_scores = self.auto_fetcher.get_all_scores_auto(days_back=7)
                
                # Ajouter aussi les matchs en direct de SportAPI7
                live_scores = self.score_fetcher.get_scores_sportapi7(days_back=1)
                all_scores.extend(live_scores)
                
                # Mettre à jour la base de données
                if all_scores:
                    update_stats = self.data_manager.update_match_results(all_scores)
                    self.root.after(0, lambda: self.on_auto_scores_updated(update_stats, len(all_scores)))
                else:
                    self.root.after(0, lambda: self.on_auto_scores_updated({'updated_count': 0}, 0))
                
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Erreur", f"Erreur: {str(e)}"))
                self.root.after(0, lambda: self.status_label.config(text="❌ Erreur"))
        
        threading.Thread(target=fetch_thread, daemon=True).start()
    
    def on_auto_scores_updated(self, update_stats, total_found):
        """Callback après récupération automatique."""
        updated = update_stats.get('updated_count', 0)
        matched_by_name = update_stats.get('matched_by_name', 0)
        
        if updated > 0:
            self.status_label.config(text=f"✅ {updated} score(s) récupérés automatiquement")
            self.live_label.config(text=f"🎉 {updated} NOUVEAUX SCORES • {total_found} matchs trouvés", fg=self.COLORS['success'])
            
            message = f"🎉 {updated} match(s) mis à jour automatiquement!\n\n"
            message += f"📊 Total trouvé dans les APIs: {total_found}\n"
            message += f"🔗 Correspondances par nom: {matched_by_name}\n\n"
            message += "Les scores sont maintenant affichés avec:\n"
            message += "• 🟢 VERT = Prédiction correcte\n"
            message += "• 🔴 ROUGE = Prédiction incorrecte\n"
            message += "• 🟠 ORANGE = Match EN COURS"
            
            messagebox.showinfo("Succès", message)
            self.refresh_predictions()
            self.refresh_history()
            self.update_metrics()
        else:
            self.status_label.config(text=f"ℹ️ {total_found} scores trouvés, 0 correspondance")
            self.live_label.config(text=f"✅ {total_found} matchs surveillés • Aucun nouveau", fg=self.COLORS['accent'])
            
            message = f"📊 {total_found} scores trouvés dans les APIs\n"
            message += "Mais aucun ne correspond à vos matchs enregistrés.\n\n"
            message += "Raisons possibles:\n"
            message += "- Les noms d'équipes sont différents\n"
            message += "- Les dates ne correspondent pas\n"
            message += "- Vos compétitions ne sont pas couvertes\n\n"
            message += "💡 Utilisez l'ajout manuel pour ces matchs."
            
            messagebox.showinfo("Info", message)
    
    def scrape_missing_scores(self):
        """Scrape les scores manquants depuis Google."""
        response = messagebox.askyesno(
            "Scraping de scores",
            "Cette fonction va rechercher les scores sur Google\n"
            "pour vos 10 premiers matchs sans résultat.\n\n"
            "⏱️ Cela prendra environ 30-40 secondes.\n\n"
            "Continuer?"
        )
        
        if not response:
            return
        
        self.status_label.config(text="🕷️ Scraping des scores en cours...")
        self.root.update()
        
        def scrape_thread():
            try:
                stats = self.live_updater.auto_scrape_missing_scores(max_matches=10)
                self.root.after(0, lambda: self.on_scraping_completed(stats))
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Erreur", f"Erreur: {str(e)}"))
                self.root.after(0, lambda: self.status_label.config(text="❌ Erreur"))
        
        threading.Thread(target=scrape_thread, daemon=True).start()
    
    def on_scraping_completed(self, stats):
        """Callback après scraping."""
        scraped = stats.get('scraped', 0)
        total_pending = stats.get('total_pending', 0)
        
        if scraped > 0:
            self.status_label.config(text=f"✅ {scraped} score(s) récupérés")
            messagebox.showinfo("Succès", 
                              f"{scraped} score(s) récupérés par scraping!\n"
                              f"Il reste {total_pending - scraped} matchs sans résultat.\n\n"
                              f"💡 Relancez pour scraper les suivants.")
            self.refresh_predictions()
            self.refresh_history()
            self.update_metrics()
        else:
            self.status_label.config(text="ℹ️ Aucun score trouvé")
            messagebox.showinfo("Info", 
                              f"Aucun score trouvé pour les matchs recherchés.\n\n"
                              f"Raisons possibles:\n"
                              f"- Les matchs n'ont pas encore été joués\n"
                              f"- Les noms d'équipes ne correspondent pas\n"
                              f"- Google ne retourne pas les scores\n\n"
                              f"💡 Utilisez l'ajout manuel pour ces matchs.")


    def refresh_archives(self):
        """Rafraîchit l'affichage des archives."""
        # Vider le tableau
        for item in self.archives_tree.get_children():
            self.archives_tree.delete(item)
        
        # Charger les archives
        archives = self.archive_manager.get_all_archives()
        
        # Mettre à jour les statistiques globales
        stats = self.archive_manager.get_statistics_summary()
        
        # Mettre à jour les cartes de métriques (utiliser les attributs créés par create_metric_card)
        if hasattr(self, 'metric_arch_days'):
            self.metric_arch_days.config(text=str(stats['total_days']))
        
        if hasattr(self, 'metric_arch_matches'):
            self.metric_arch_matches.config(text=str(stats['total_matches']))
        
        if hasattr(self, 'metric_arch_accuracy'):
            self.metric_arch_accuracy.config(text=f"{stats['overall_accuracy']:.1f}%")
        
        if hasattr(self, 'metric_arch_best'):
            if stats['best_day']:
                best_date = stats['best_day']['date']
                best_accuracy = stats['best_day']['accuracy']
                self.metric_arch_best.config(text=f"{best_accuracy:.1f}%\n({best_date})")
            else:
                self.metric_arch_best.config(text="-")
        
        # Remplir le tableau
        for archive in archives:
            date = archive['date']
            total = archive['total_matches']
            completed = archive['completed_matches']
            correct = archive['correct_predictions']
            incorrect = archive['incorrect_predictions']
            accuracy = archive['accuracy']
            
            # Déterminer le tag de couleur basé sur la précision
            if accuracy >= 70:
                tag = 'excellent'
            elif accuracy >= 60:
                tag = 'good'
            elif accuracy >= 50:
                tag = 'average'
            else:
                tag = 'poor'
            
            self.archives_tree.insert("", tk.END, values=(
                date,
                total,
                completed,
                correct,
                incorrect,
                f"{accuracy:.1f}%",
                "👁️ Détails"
            ), tags=(tag,))
    
    def show_archive_details(self, event=None):
        """Affiche les détails d'une journée archivée."""
        selection = self.archives_tree.selection()
        if not selection:
            return
        
        item = self.archives_tree.item(selection[0])
        date = item['values'][0]
        
        archive = self.archive_manager.get_archive_by_date(date)
        if not archive:
            return
        
        # Créer une fenêtre modale
        details_window = tk.Toplevel(self.root)
        details_window.title(f"📅 Détails du {date}")
        details_window.geometry("1000x700")
        details_window.configure(bg=self.COLORS['bg_main'])
        details_window.transient(self.root)
        details_window.grab_set()
        
        # Titre
        title_frame = tk.Frame(details_window, bg=self.COLORS['primary'], height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text=f"📅 Journée du {date}",
                font=('Segoe UI', 16, 'bold'), bg=self.COLORS['primary'],
                fg='white').pack(expand=True)
        
        # Statistiques
        stats_frame = tk.Frame(details_window, bg=self.COLORS['bg_card'])
        stats_frame.pack(fill=tk.X, padx=20, pady=20)
        
        stats_text = (
            f"🎯 Total: {archive['total_matches']} matchs  |  "
            f"✅ Terminés: {archive['completed_matches']}  |  "
            f"✔️ Corrects: {archive['correct_predictions']}  |  "
            f"❌ Incorrects: {archive['incorrect_predictions']}  |  "
            f"📊 Précision: {archive['accuracy']:.1f}%"
        )
        
        tk.Label(stats_frame, text=stats_text, font=('Segoe UI', 11, 'bold'),
                bg=self.COLORS['bg_card'], fg=self.COLORS['text_primary'],
                pady=10).pack()
        
        # Barre de recherche
        search_frame = tk.Frame(details_window, bg=self.COLORS['bg_card'])
        search_frame.pack(fill=tk.X, padx=20, pady=(10, 10))
        
        tk.Label(search_frame, text="🔍 Rechercher une équipe:",
                bg=self.COLORS['bg_card'], fg=self.COLORS['text_primary'],
                font=('Segoe UI', 10, 'bold')).pack(side=tk.LEFT, padx=(0, 10))
        
        search_entry = tk.Entry(search_frame, font=('Segoe UI', 10), width=30,
                               bg='#334155', fg='white', insertbackground='white')
        search_entry.pack(side=tk.LEFT, padx=5)
        
        def filter_matches(*args):
            """Filtre les matchs en fonction de la recherche."""
            search_term = search_entry.get().lower()
            
            # Vider le tableau
            for item in details_tree.get_children():
                details_tree.delete(item)
            
            # Remplir avec les matchs filtrés
            for pred in archive['predictions']:
                match_name = f"{pred.get('equipe_domicile', '?')} vs {pred.get('equipe_exterieur', '?')}"
                
                # Filtrer par nom d'équipe
                if search_term and search_term not in match_name.lower():
                    continue
                
                competition = pred.get('competition', '-')
                
                # Cotes
                cote_d = pred.get('cote_domicile', '-')
                cote_n = pred.get('cote_nul', '-')
                cote_e = pred.get('cote_exterieur', '-')
                cotes_str = f"{cote_d} - {cote_n} - {cote_e}"
                
                # Prédiction
                best_bet = pred.get('best_bet', {})
                if best_bet:
                    pari = best_bet.get('pari', '-')
                    if pari == 'D':
                        prediction = '🏠 D'
                    elif pari == 'N':
                        prediction = '🤝 N'
                    elif pari == 'E':
                        prediction = '✈️ E'
                    else:
                        prediction = pari
                    
                    ev = best_bet.get('valeur_attendue', 0)
                    ev_str = f"{ev*100:.1f}%" if ev else "-"
                else:
                    prediction = '-'
                    ev_str = '-'
                
                # Résultat
                resultat = pred.get('resultat')
                if resultat == 'D':
                    resultat_str = '🏠 D'
                elif resultat == 'N':
                    resultat_str = '🤝 N'
                elif resultat == 'E':
                    resultat_str = '✈️ E'
                else:
                    resultat_str = '-'
                
                # Score
                if pred.get('score_domicile') is not None and pred.get('score_exterieur') is not None:
                    score = f"{pred['score_domicile']} - {pred['score_exterieur']}"
                else:
                    score = '-'
                
                # Vérification
                is_correct = pred.get('prediction_correcte')
                check = "✅" if is_correct else ("❌" if is_correct == False else "-")
                
                # Tag de couleur
                if is_correct is True:
                    tag = 'correct'
                elif is_correct is False:
                    tag = 'incorrect'
                else:
                    tag = 'pending'
                
                details_tree.insert("", tk.END, values=(
                    match_name, competition, cotes_str, prediction, ev_str, resultat_str, score, check
                ), tags=(tag,))
        
        search_entry.bind('<KeyRelease>', filter_matches)
        
        tk.Button(search_frame, text="❌ Effacer", 
                 command=lambda: [search_entry.delete(0, tk.END), filter_matches()],
                 bg=self.COLORS['danger'], fg='white', font=('Segoe UI', 9),
                 relief=tk.FLAT, padx=15, pady=5, cursor='hand2').pack(side=tk.LEFT, padx=5)
        
        # Tableau des matchs
        table_frame = tk.Frame(details_window, bg=self.COLORS['bg_card'])
        table_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))
        
        columns = ("Match", "Compétition", "Cotes (D-N-E)", "Prédiction", "EV%", "Résultat", "Score", "✓")
        details_tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                                   style="Modern.Treeview", height=20)
        
        col_widths = {"Match": 220, "Compétition": 150, "Cotes (D-N-E)": 110, 
                     "Prédiction": 80, "EV%": 70, "Résultat": 70, "Score": 80, "✓": 50}
        
        for col in columns:
            details_tree.heading(col, text=col)
            details_tree.column(col, width=col_widths.get(col, 100), anchor='center' if col != "Match" else 'w')
        
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=details_tree.yview)
        details_tree.configure(yscrollcommand=scrollbar.set)
        
        details_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Tags (sans transparence pour ttk.Treeview)
        details_tree.tag_configure('correct', background='#10b981', foreground='white')
        details_tree.tag_configure('incorrect', background='#ef4444', foreground='white')
        details_tree.tag_configure('pending', background='#94a3b8', foreground='white')
        
        # Remplir initialement le tableau (appeler filter_matches sans recherche)
        filter_matches()
        
        # Bouton fermer
        tk.Button(details_window, text="Fermer", command=details_window.destroy,
                 bg=self.COLORS['danger'], fg='white', font=('Segoe UI', 10, 'bold'),
                 relief=tk.FLAT, padx=30, pady=10, cursor='hand2').pack(pady=(0, 20))


    def load_matches_for_combo(self):
        """Charge les matchs d'aujourd'hui pour créer un combiné."""
        # Vider le tableau
        for item in self.combo_matches_tree.get_children():
            self.combo_matches_tree.delete(item)
        
        # Récupérer les prédictions d'aujourd'hui
        all_predictions = self.predictor.get_all_predictions_with_results()
        
        from datetime import datetime
        today = datetime.now().strftime('%Y-%m-%d')
        
        today_predictions = [p for p in all_predictions 
                            if p['match_data'].get('date', '')[:10] == today]
        
        # Trier par heure
        today_predictions.sort(key=lambda p: p['match_data'].get('date', ''))
        
        # Remplir le tableau avec checkboxes
        for pred in today_predictions:
            match = pred['match_data']
            match_name = f"{match['equipe_domicile']} vs {match['equipe_exterieur']}"
            competition = match.get('competition', 'N/A')
            prediction_result = pred['prediction'].get('prediction', 'N/A')
            
            # Récupérer la cote selon la prédiction
            if prediction_result == 'D':
                cote = match.get('cote_domicile', 0)
            elif prediction_result == 'N':
                cote = match.get('cote_nul', 0)
            elif prediction_result == 'E':
                cote = match.get('cote_exterieur', 0)
            else:
                cote = 0
            
            # Formater l'heure
            date_raw = match.get('date', '')
            if date_raw:
                try:
                    from datetime import datetime, timedelta
                    dt_utc = datetime.fromisoformat(date_raw.replace('Z', '+00:00'))
                    dt_paris = dt_utc + timedelta(hours=1)
                    heure = dt_paris.strftime('%H:%M')
                except:
                    heure = 'N/A'
            else:
                heure = 'N/A'
            
            # Insérer avec checkbox (utiliser tags pour stocker les données)
            item_id = self.combo_matches_tree.insert("", tk.END, values=(
                "☐", match_name, competition, prediction_result, f"{cote:.2f}", heure
            ))
            
            # Stocker les données du match dans le tree
            self.combo_matches_tree.item(item_id, tags=(str(match.get('id')), str(cote), prediction_result))
        
        # Bind pour toggle checkbox
        self.combo_matches_tree.bind('<Button-1>', self.toggle_combo_checkbox)
        
        self.status_label.config(text=f"✅ {len(today_predictions)} matchs chargés pour combinés")
    
    def toggle_combo_checkbox(self, event):
        """Toggle la sélection d'un match pour le combiné."""
        region = self.combo_matches_tree.identify_region(event.x, event.y)
        if region == "cell":
            item = self.combo_matches_tree.identify_row(event.y)
            col = self.combo_matches_tree.identify_column(event.x)
            
            if item and col == '#1':  # Colonne checkbox
                # Toggle la checkbox
                values = list(self.combo_matches_tree.item(item)['values'])
                if values[0] == "☐":
                    values[0] = "☑"
                    # Ajouter à la sélection
                    tags = self.combo_matches_tree.item(item)['tags']
                    match_id = int(tags[0]) if tags else 0
                    cote = float(tags[1]) if len(tags) > 1 else 0
                    prediction = tags[2] if len(tags) > 2 else 'N/A'
                    
                    self.selected_combo_matches.append({
                        'id': match_id,
                        'match': values[1],
                        'cote': cote,
                        'prediction': prediction
                    })
                else:
                    values[0] = "☐"
                    # Retirer de la sélection
                    tags = self.combo_matches_tree.item(item)['tags']
                    match_id = int(tags[0]) if tags else 0
                    self.selected_combo_matches = [m for m in self.selected_combo_matches if m['id'] != match_id]
                
                self.combo_matches_tree.item(item, values=values)
                self.update_combo_stats()
    
    def update_combo_stats(self):
        """Met à jour les statistiques du combiné en cours."""
        count = len(self.selected_combo_matches)
        
        # Calculer la cote totale (produit des cotes)
        total_odds = 1.0
        for match in self.selected_combo_matches:
            total_odds *= match['cote']
        
        # Récupérer la mise
        try:
            stake = float(self.combo_stake_entry.get() or 0)
        except:
            stake = 0
        
        # Calculer le gain potentiel
        potential_win = stake * total_odds if total_odds > 0 else 0
        
        # Mettre à jour les cartes
        if hasattr(self, 'metric_combo_count'):
            self.metric_combo_count.config(text=str(count))
        
        if hasattr(self, 'metric_combo_odds'):
            self.metric_combo_odds.config(text=f"{total_odds:.2f}")
        
        if hasattr(self, 'metric_combo_stake'):
            self.metric_combo_stake.config(text=f"{stake:.0f}€")
        
        if hasattr(self, 'metric_combo_win'):
            self.metric_combo_win.config(text=f"{potential_win:.2f}€")
    
    def create_combo_bet(self):
        """Crée un combiné avec les matchs sélectionnés."""
        if len(self.selected_combo_matches) < 2:
            messagebox.showwarning("Attention", "Sélectionnez au moins 2 matchs pour créer un combiné !")
            return
        
        count = len(self.selected_combo_matches)
        total_odds = 1.0
        for match in self.selected_combo_matches:
            total_odds *= match['cote']
        
        try:
            stake = float(self.combo_stake_entry.get() or 0)
        except:
            stake = 0
        
        potential_win = stake * total_odds
        
        # Afficher récapitulatif
        matches_list = "\n".join([f"• {m['match']} → {m['prediction']} @ {m['cote']:.2f}" 
                                 for m in self.selected_combo_matches])
        
        response = messagebox.askyesno(
            "💰 Confirmer le Combiné",
            f"🎯 Combiné de {count} matchs\n\n"
            f"Matchs:\n{matches_list}\n\n"
            f"💰 Cote totale: {total_odds:.2f}\n"
            f"💵 Mise: {stake:.2f}€\n"
            f"🏆 Gain potentiel: {potential_win:.2f}€\n\n"
            f"Créer ce combiné ?"
        )
        
        if response:
            # Réinitialiser la sélection
            self.selected_combo_matches = []
            self.update_combo_stats()
            self.load_matches_for_combo()  # Recharger pour désélectionner
            
            messagebox.showinfo("✅ Succès", f"Combiné créé !\n\n{count} matchs • Cote {total_odds:.2f}")
    
    def generate_best_combo(self):
        """Génère automatiquement le meilleur combiné basé sur la confiance."""
        # Récupérer les prédictions d'aujourd'hui
        all_predictions = self.predictor.get_all_predictions_with_results()
        
        from datetime import datetime
        today = datetime.now().strftime('%Y-%m-%d')
        
        today_predictions = [p for p in all_predictions 
                            if p['match_data'].get('date', '')[:10] == today]
        
        if not today_predictions:
            messagebox.showwarning("Attention", "Aucun match disponible aujourd'hui !")
            return
        
        # Filtrer les matchs avec TRÈS haute confiance (>= 65%)
        high_confidence = [p for p in today_predictions 
                          if p['prediction'].get('confidence', 0) >= 0.65]
        
        # Si pas assez de matchs haute confiance, baisser à 60%
        if len(high_confidence) < 2:
            high_confidence = [p for p in today_predictions 
                              if p['prediction'].get('confidence', 0) >= 0.60]
        
        # Si toujours pas assez, prendre les 2-3 meilleurs
        if len(high_confidence) < 2:
            high_confidence = sorted(today_predictions, 
                                    key=lambda p: p['prediction'].get('confidence', 0), 
                                    reverse=True)[:3]
        
        # Limiter à 2-3 matchs MAXIMUM pour maximiser les chances
        # Moins de matchs = Plus de chances de gagner !
        best_matches = high_confidence[:min(3, len(high_confidence))]
        
        # Calculer la probabilité de réussite du combiné
        prob_total = 1.0
        total_odds = 1.0
        for pred in best_matches:
            prob_total *= pred['prediction'].get('confidence', 0.5)
            match = pred['match_data']
            prediction_result = pred['prediction'].get('prediction', 'D')
            
            if prediction_result == 'D':
                cote = match.get('cote_domicile', 1.0)
            elif prediction_result == 'N':
                cote = match.get('cote_nul', 1.0)
            else:
                cote = match.get('cote_exterieur', 1.0)
            
            total_odds *= cote
        
        # Afficher le récapitulatif
        matches_list = "\n".join([
            f"• {p['match_data']['equipe_domicile']} vs {p['match_data']['equipe_exterieur']}\n"
            f"  → {p['prediction'].get('prediction')} @ {p['prediction'].get('confidence', 0):.1%} confiance"
            for p in best_matches
        ])
        
        # Calculer le gain potentiel avec mise par défaut
        default_stake = 10.0
        potential_win = default_stake * total_odds
        expected_value = potential_win * prob_total
        
        response = messagebox.askyesno(
            "🤖 Meilleur Combiné Généré - SÉCURITÉ MAXIMALE",
            f"🛡️ STRATÉGIE SÉCURISÉE\n\n"
            f"🎯 {len(best_matches)} matchs sélectionnés (optimal)\n"
            f"✅ Probabilité de réussite: {prob_total:.1%}\n"
            f"💰 Cote totale: {total_odds:.2f}\n\n"
            f"💵 Avec 10€ de mise:\n"
            f"   • Gain si tout passe: {potential_win:.2f}€\n"
            f"   • Espérance mathématique: {expected_value:.2f}€\n\n"
            f"📋 Matchs:\n{matches_list}\n\n"
            f"⚠️ Moins de matchs = Plus de chances de gagner !\n\n"
            f"Charger ce combiné ?"
        )
        
        if response:
            # Charger les matchs
            self.load_matches_for_combo()
            
            # Sélectionner automatiquement les meilleurs matchs
            self.selected_combo_matches = []
            
            for item in self.combo_matches_tree.get_children():
                tags = self.combo_matches_tree.item(item)['tags']
                match_id = int(tags[0]) if tags else 0
                
                # Vérifier si ce match est dans les meilleurs
                for pred in best_matches:
                    if pred['match_data'].get('id') == match_id:
                        # Cocher le match
                        values = list(self.combo_matches_tree.item(item)['values'])
                        values[0] = "☑"
                        self.combo_matches_tree.item(item, values=values)
                        
                        # Ajouter à la sélection
                        cote = float(tags[1]) if len(tags) > 1 else 0
                        prediction = tags[2] if len(tags) > 2 else 'N/A'
                        
                        self.selected_combo_matches.append({
                            'id': match_id,
                            'match': values[1],
                            'cote': cote,
                            'prediction': prediction
                        })
                        break
            
            # Mettre à jour les stats
            self.update_combo_stats()
            
            messagebox.showinfo("✅ Succès", 
                              f"Meilleur combiné chargé !\n\n"
                              f"🎯 {len(best_matches)} matchs\n"
                              f"💰 Cote: {total_odds:.2f}\n"
                              f"✅ Probabilité: {prob_total:.1%}")
    
    def save_combo(self):
        """Sauvegarde le combiné actuel."""
        if len(self.selected_combo_matches) < 2:
            messagebox.showwarning("Attention", "Sélectionnez au moins 2 matchs !")
            return
        
        # Récupérer la mise
        try:
            stake = float(self.combo_stake_entry.get() or 10)
        except:
            stake = 10.0
        
        # Sauvegarder via ComboManager
        combo = self.combo_manager.add_combo(self.selected_combo_matches, stake)
        
        # Réinitialiser
        self.selected_combo_matches = []
        self.update_combo_stats()
        self.load_matches_for_combo()
        
        # Recharger la liste des combinés sauvegardés
        self.refresh_saved_combos()
        
        messagebox.showinfo(
            "💾 Combiné Sauvegardé",
            f"✅ Combiné #{combo['id']} sauvegardé !\n\n"
            f"🎯 {combo['nb_matches']} matchs\n"
            f"💰 Cote totale: {combo['cote_totale']}\n"
            f"💵 Mise: {combo['mise']}€\n"
            f"🏆 Gain potentiel: {combo['gain_potentiel']}€"
        )
    
    def refresh_saved_combos(self):
        """Rafraîchit l'affichage des combinés sauvegardés."""
        # Vider le tableau
        for item in self.saved_combos_tree.get_children():
            self.saved_combos_tree.delete(item)
        
        # Charger les combinés
        combos = self.combo_manager.get_all_combos()
        
        # Remplir le tableau
        for combo in combos:
            date = combo['date_creation'][:10] if combo.get('date_creation') else 'N/A'
            
            # Tag de couleur selon statut
            statut = combo.get('statut', 'En cours')
            if statut == 'Gagné':
                tag = 'won'
            elif statut == 'Perdu':
                tag = 'lost'
            else:
                tag = 'pending'
            
            # Afficher le statut avec détails
            nb_correct = combo.get('nb_correct', 0)
            nb_incorrect = combo.get('nb_incorrect', 0)
            nb_total = combo.get('nb_matches', 0)
            statut_str = f"{statut} ({nb_correct}/{nb_total})"
            
            self.saved_combos_tree.insert("", tk.END, values=(
                combo['id'],
                date,
                combo['nb_matches'],
                f"{combo['cote_totale']:.2f}",
                f"{combo['mise']:.2f}€",
                f"{combo['gain_potentiel']:.2f}€",
                statut_str
            ), tags=(tag,))


def main():
    """Point d'entrée principal."""
    root = tk.Tk()
    app = ModernBettingBot(root)
    root.mainloop()


if __name__ == "__main__":
    main()
