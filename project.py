"""
Smart Inventory Management System - Version avec interface graphique Tkinter
"""
import json
import datetime
import os
from collections import defaultdict
try:
    import matplotlib.pyplot as plt
    HAS_MATPLOTLIB = True
except ImportError:
    HAS_MATPLOTLIB = False

# Import Tkinter
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog, scrolledtext
from tkinter import font as tkfont
import threading

class InventorySystemGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Inventory Management System")
        self.root.geometry("1200x700")
        
        # Initialiser le système d'inventaire existant
        self.system = InventorySystem()
        
        # Style
        self.setup_styles()
        
        # Interface graphique
        self.setup_gui()
        
        # Charger les données
        self.refresh_display()
    
    def setup_styles(self):
        """Configurer les styles"""
        self.title_font = tkfont.Font(family="Arial", size=16, weight="bold")
        self.normal_font = tkfont.Font(family="Arial", size=10)
        self.bold_font = tkfont.Font(family="Arial", size=10, weight="bold")
        
        # Couleurs
        self.bg_color = "#f0f0f0"
        self.header_color = "#2c3e50"
        self.button_color = "#3498db"
        self.button_hover = "#2980b9"
        self.alert_color = "#e74c3c"
        self.success_color = "#27ae60"
    
    def setup_gui(self):
        """Créer l'interface graphique"""
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Configurer le redimensionnement
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(1, weight=1)
        
        # Titre
        title_label = ttk.Label(
            main_frame, 
            text="📦 SMART INVENTORY MANAGEMENT SYSTEM",
            font=self.title_font,
            foreground=self.header_color
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Panneau de contrôle (gauche)
        control_frame = ttk.LabelFrame(main_frame, text="Menu", padding="10")
        control_frame.grid(row=1, column=0, sticky=(tk.N, tk.S, tk.W), padx=(0, 10))
        
        # Boutons du menu
        buttons = [
            ("📥 Ajouter produit", self.add_product_gui),
            ("📤 Mettre à jour stock", self.update_quantity_gui),
            ("🔍 Rechercher", self.search_product_gui),
            ("📋 Afficher tout", self.show_all_gui),
            ("📊 Rapports", self.generate_reports_gui),
            ("📈 Visualiser", self.visualize_data_gui),
            ("🗑️ Supprimer", self.delete_product_gui),
            ("⚙️ Paramètres", self.system_settings_gui),
            ("💾 Sauvegarder", self.save_data_gui),
            ("🔄 Actualiser", self.refresh_display)
        ]
        
        for i, (text, command) in enumerate(buttons):
            btn = tk.Button(
                control_frame,
                text=text,
                command=command,
                bg=self.button_color,
                fg="white",
                font=self.bold_font,
                relief=tk.RAISED,
                cursor="hand2",
                width=20,
                height=2
            )
            btn.grid(row=i, column=0, pady=5, sticky=tk.W+tk.E)
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg=self.button_hover))
            btn.bind("<Leave>", lambda e, b=btn: b.config(bg=self.button_color))
        
        # Statistiques
        stats_frame = ttk.LabelFrame(control_frame, text="Statistiques", padding="10")
        stats_frame.grid(row=len(buttons), column=0, pady=20, sticky=tk.W+tk.E)
        
        self.stats_label = ttk.Label(stats_frame, text="Chargement...", font=self.normal_font)
        self.stats_label.pack()
        
        # Zone d'affichage principal (droite)
        display_frame = ttk.LabelFrame(main_frame, text="Inventaire", padding="10")
        display_frame.grid(row=1, column=1, sticky=(tk.N, tk.S, tk.E, tk.W))
        
        # Barre de recherche
        search_frame = ttk.Frame(display_frame)
        search_frame.pack(fill=tk.X, pady=(0, 10))
        
        ttk.Label(search_frame, text="Recherche rapide:").pack(side=tk.LEFT, padx=(0, 5))
        self.search_var = tk.StringVar()
        self.search_entry = ttk.Entry(search_frame, textvariable=self.search_var, width=30)
        self.search_entry.pack(side=tk.LEFT, padx=(0, 5))
        self.search_entry.bind("<Return>", lambda e: self.quick_search())
        
        ttk.Button(search_frame, text="🔍", command=self.quick_search).pack(side=tk.LEFT)
        ttk.Button(search_frame, text="Effacer", command=self.clear_search).pack(side=tk.LEFT, padx=(5, 0))
        
        # Treeview pour afficher l'inventaire
        columns = ("ID", "Nom", "Catégorie", "Stock", "Prix", "Valeur", "Statut")
        self.tree = ttk.Treeview(display_frame, columns=columns, show="headings", height=20)
        
        # Définir les colonnes
        col_widths = [80, 200, 120, 80, 80, 100, 80]
        for col, width in zip(columns, col_widths):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor=tk.CENTER if col in ["Stock", "Prix", "Valeur"] else tk.W)
        
        # Barre de défilement
        scrollbar = ttk.Scrollbar(display_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack treeview et scrollbar
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Menu contextuel
        self.context_menu = tk.Menu(self.root, tearoff=0)
        self.context_menu.add_command(label="Voir détails", command=self.show_product_details)
        self.context_menu.add_command(label="Modifier stock", command=self.update_quantity_gui)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="Supprimer", command=self.delete_product_gui)
        
        self.tree.bind("<Button-3>", self.show_context_menu)
        self.tree.bind("<Double-Button-1>", lambda e: self.show_product_details())
        
        # Barre d'état
        self.status_bar = ttk.Label(main_frame, text="Prêt", relief=tk.SUNKEN, anchor=tk.W)
        self.status_bar.grid(row=2, column=0, columnspan=2, sticky=(tk.W, tk.E), pady=(10, 0))
    
    def refresh_display(self, search_term=""):
        """Actualiser l'affichage de l'inventaire"""
        # Vider le treeview
        for item in self.tree.get_children():
            self.tree.delete(item)
        
        # Filtrer les produits si recherche
        products = self.system.inventory.items()
        if search_term:
            search_term = search_term.lower()
            products = [(pid, p) for pid, p in products 
                       if search_term in pid.lower() or 
                          search_term in p['name'].lower() or
                          search_term in p['category'].lower()]
        
        # Ajouter les produits au treeview
        low_stock_count = 0
        for pid, product in sorted(products, key=lambda x: x[0]):
            quantity = product['quantity']
            price = product['price']
            value = quantity * price
            
            # Déterminer le statut
            if quantity == 0:
                status = "RUPTURE"
                tag = "out_of_stock"
            elif quantity <= product['min_stock']:
                status = "STOCK BAS"
                tag = "low_stock"
                low_stock_count += 1
            else:
                status = "OK"
                tag = "normal"
            
            self.tree.insert("", tk.END, values=(
                pid,
                product['name'],
                product['category'],
                quantity,
                f"{price:.2f}€",
                f"{value:.2f}€",
                status
            ), tags=(tag,))
        
        # Configurer les tags pour les couleurs
        self.tree.tag_configure("low_stock", foreground="red")
        self.tree.tag_configure("out_of_stock", foreground="orange")
        
        # Mettre à jour les statistiques
        total_value = sum(p['quantity'] * p['price'] for p in self.system.inventory.values())
        total_items = sum(p['quantity'] for p in self.system.inventory.values())
        
        stats_text = (f"Produits: {len(self.system.inventory)}\n"
                     f"Unités totales: {total_items}\n"
                     f"Valeur totale: {total_value:.2f}€\n"
                     f"Alertes stock bas: {low_stock_count}")
        self.stats_label.config(text=stats_text)
        
        # Mettre à jour la barre d'état
        self.status_bar.config(text=f"Afficher {len(products)} produits")
    
    def quick_search(self):
        """Recherche rapide"""
        search_term = self.search_var.get()
        self.refresh_display(search_term)
    
    def clear_search(self):
        """Effacer la recherche"""
        self.search_var.set("")
        self.refresh_display()
    
    def show_context_menu(self, event):
        """Afficher le menu contextuel"""
        item = self.tree.identify_row(event.y)
        if item:
            self.tree.selection_set(item)
            self.context_menu.post(event.x_root, event.y_root)
    
    def get_selected_product(self):
        """Obtenir le produit sélectionné"""
        selection = self.tree.selection()
        if selection:
            item = self.tree.item(selection[0])
            return item['values'][0]  # Retourne l'ID
        return None
    
    def show_product_details(self):
        """Afficher les détails du produit sélectionné"""
        pid = self.get_selected_product()
        if pid and pid in self.system.inventory:
            product = self.system.inventory[pid]
            
            details = f"ID: {pid}\n"
            details += f"Nom: {product['name']}\n"
            details += f"Catégorie: {product['category']}\n"
            details += f"Stock: {product['quantity']} (min: {product['min_stock']})\n"
            details += f"Prix: {product['price']:.2f}€\n"
            details += f"Valeur: {product['quantity'] * product['price']:.2f}€\n"
            details += f"Ajouté le: {product['added_date']}\n"
            details += f"Dernière mise à jour: {product['last_updated']}"
            
            messagebox.showinfo(f"Détails - {pid}", details)
    
    # Méthodes GUI pour chaque fonctionnalité
    
    def add_product_gui(self):
        """Interface pour ajouter un produit"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Ajouter un produit")
        dialog.geometry("500x450")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Variables
        auto_id = self.system.generate_id()
        name_var = tk.StringVar()
        category_var = tk.StringVar()
        quantity_var = tk.StringVar(value="0")
        price_var = tk.StringVar(value="0.00")
        min_stock_var = tk.StringVar(value="5")
        
        # Widgets
        ttk.Label(dialog, text="AJOUTER UN NOUVEAU PRODUIT", font=self.title_font).pack(pady=10)
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        # ID
        id_frame = ttk.Frame(frame)
        id_frame.pack(fill=tk.X, pady=5)
        ttk.Label(id_frame, text="ID:").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Label(id_frame, text=auto_id, font=self.bold_font).pack(side=tk.LEFT)
        
        # Nom
        ttk.Label(frame, text="Nom du produit:").pack(anchor=tk.W, pady=(10, 0))
        ttk.Entry(frame, textvariable=name_var, width=40).pack(fill=tk.X, pady=5)
        
        # Catégorie
        ttk.Label(frame, text="Catégorie:").pack(anchor=tk.W, pady=(10, 0))
        category_combo = ttk.Combobox(frame, textvariable=category_var, 
                                     values=self.system.categories, width=38)
        category_combo.pack(fill=tk.X, pady=5)
        
        # Quantité, Prix, Stock min
        grid_frame = ttk.Frame(frame)
        grid_frame.pack(fill=tk.X, pady=10)
        
        ttk.Label(grid_frame, text="Quantité:").grid(row=0, column=0, sticky=tk.W, pady=5)
        ttk.Entry(grid_frame, textvariable=quantity_var, width=15).grid(row=0, column=1, padx=(5, 20))
        
        ttk.Label(grid_frame, text="Prix (€):").grid(row=0, column=2, sticky=tk.W, pady=5)
        ttk.Entry(grid_frame, textvariable=price_var, width=15).grid(row=0, column=3)
        
        ttk.Label(grid_frame, text="Stock min:").grid(row=1, column=0, sticky=tk.W, pady=5)
        ttk.Entry(grid_frame, textvariable=min_stock_var, width=15).grid(row=1, column=1, padx=(5, 20))
        
        # Boutons
        button_frame = ttk.Frame(dialog, padding="10")
        button_frame.pack(fill=tk.X)
        
        def add_product():
            try:
                name = name_var.get().strip()
                category = category_var.get().strip()
                quantity = int(quantity_var.get())
                price = float(price_var.get())
                min_stock = int(min_stock_var.get())
                
                if not name or not category:
                    messagebox.showerror("Erreur", "Le nom et la catégorie sont obligatoires!")
                    return
                
                # Utiliser le système existant pour ajouter
                self.system.inventory[auto_id] = {
                    'name': name,
                    'quantity': quantity,
                    'price': price,
                    'category': category,
                    'min_stock': min_stock,
                    'added_date': datetime.datetime.now().strftime("%Y-%m-%d"),
                    'last_updated': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                }
                
                self.system.log_transaction(auto_id, "AJOUT", quantity, f"Nouveau: {name}")
                
                if category not in self.system.categories:
                    self.system.categories.append(category)
                
                messagebox.showinfo("Succès", f"Produit {auto_id} ajouté avec succès!")
                dialog.destroy()
                self.refresh_display()
                
            except ValueError:
                messagebox.showerror("Erreur", "Veuillez entrer des nombres valides!")
        
        ttk.Button(button_frame, text="Ajouter", command=add_product, 
                  style="Accent.TButton").pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Annuler", command=dialog.destroy).pack(side=tk.RIGHT)
    
    def update_quantity_gui(self):
        """Interface pour mettre à jour la quantité"""
        pid = self.get_selected_product()
        if not pid or pid not in self.system.inventory:
            pid = simpledialog.askstring("Mettre à jour", "ID du produit:", parent=self.root)
        
        if not pid or pid not in self.system.inventory:
            messagebox.showerror("Erreur", "Produit non trouvé!")
            return
        
        product = self.system.inventory[pid]
        
        dialog = tk.Toplevel(self.root)
        dialog.title(f"Mettre à jour - {pid}")
        dialog.geometry("400x300")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Variables
        current_qty = tk.StringVar(value=str(product['quantity']))
        update_type = tk.IntVar(value=1)
        amount_var = tk.StringVar(value="0")
        
        # Widgets
        ttk.Label(dialog, text=f"MISE À JOUR: {product['name']}", 
                 font=self.title_font).pack(pady=10)
        
        info_frame = ttk.Frame(dialog, padding="10")
        info_frame.pack(fill=tk.X)
        
        ttk.Label(info_frame, text=f"Stock actuel: {product['quantity']}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"Stock minimum: {product['min_stock']}").pack(anchor=tk.W)
        ttk.Label(info_frame, text=f"Prix: {product['price']:.2f}€").pack(anchor=tk.W)
        
        # Type de mise à jour
        ttk.Label(dialog, text="Type:").pack(anchor=tk.W, padx=20, pady=(10, 0))
        
        radio_frame = ttk.Frame(dialog, padding="10")
        radio_frame.pack(fill=tk.X)
        
        ttk.Radiobutton(radio_frame, text="Vente (réduire)", variable=update_type, value=1).pack(anchor=tk.W)
        ttk.Radiobutton(radio_frame, text="Réapprovisionnement (augmenter)", variable=update_type, value=2).pack(anchor=tk.W)
        ttk.Radiobutton(radio_frame, text="Ajustement manuel", variable=update_type, value=3).pack(anchor=tk.W)
        
        # Quantité
        input_frame = ttk.Frame(dialog, padding="10")
        input_frame.pack(fill=tk.X)
        
        ttk.Label(input_frame, text="Quantité:").pack(side=tk.LEFT)
        ttk.Entry(input_frame, textvariable=amount_var, width=10).pack(side=tk.LEFT, padx=10)
        
        # Boutons
        button_frame = ttk.Frame(dialog, padding="10")
        button_frame.pack(fill=tk.X)
        
        def process_update():
            try:
                amount = int(amount_var.get())
                if amount <= 0:
                    messagebox.showerror("Erreur", "La quantité doit être positive!")
                    return
                
                update_type_val = update_type.get()
                
                # Utiliser le système existant
                if update_type_val == 1:  # Vente
                    if amount > product['quantity']:
                        messagebox.showerror("Erreur", "Quantité insuffisante en stock!")
                        return
                    product['quantity'] -= amount
                    action = "VENTE"
                    details = f"Vendu {amount} unités"
                elif update_type_val == 2:  # Réappro
                    product['quantity'] += amount
                    action = "RÉAPPRO"
                    details = f"Ajouté {amount} unités"
                else:  # Ajustement
                    product['quantity'] = amount
                    action = "AJUSTEMENT"
                    details = f"Stock ajusté à {amount}"
                
                product['last_updated'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                self.system.log_transaction(pid, action, amount, details)
                
                messagebox.showinfo("Succès", f"Stock mis à jour: {product['quantity']} unités")
                
                if product['quantity'] <= product['min_stock']:
                    messagebox.showwarning("Alerte", 
                        f"Stock bas! ({product['quantity']}/{product['min_stock']})")
                
                dialog.destroy()
                self.refresh_display()
                
            except ValueError:
                messagebox.showerror("Erreur", "Veuillez entrer un nombre valide!")
        
        ttk.Button(button_frame, text="Mettre à jour", command=process_update,
                  style="Accent.TButton").pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Annuler", command=dialog.destroy).pack(side=tk.RIGHT)
    
    def search_product_gui(self):
        """Interface de recherche"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Recherche avancée")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        # Variables
        search_type = tk.IntVar(value=1)
        search_term = tk.StringVar()
        results_text = tk.StringVar(value="")
        
        # Widgets
        ttk.Label(dialog, text="RECHERCHE AVANCÉE", font=self.title_font).pack(pady=10)
        
        # Type de recherche
        search_frame = ttk.LabelFrame(dialog, text="Type de recherche", padding="10")
        search_frame.pack(fill=tk.X, padx=20, pady=10)
        
        ttk.Radiobutton(search_frame, text="Par ID", variable=search_type, value=1).pack(anchor=tk.W)
        ttk.Radiobutton(search_frame, text="Par nom (recherche partielle)", variable=search_type, value=2).pack(anchor=tk.W)
        ttk.Radiobutton(search_frame, text="Par catégorie", variable=search_type, value=3).pack(anchor=tk.W)
        ttk.Radiobutton(search_frame, text="Stock bas", variable=search_type, value=4).pack(anchor=tk.W)
        
        # Terme de recherche
        term_frame = ttk.Frame(dialog, padding="10")
        term_frame.pack(fill=tk.X)
        
        ttk.Label(term_frame, text="Recherche:").pack(side=tk.LEFT)
        ttk.Entry(term_frame, textvariable=search_term, width=30).pack(side=tk.LEFT, padx=10)
        
        # Résultats
        results_frame = ttk.LabelFrame(dialog, text="Résultats", padding="10")
        results_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        results_textbox = scrolledtext.ScrolledText(results_frame, height=10, width=50)
        results_textbox.pack(fill=tk.BOTH, expand=True)
        
        def perform_search():
            search_type_val = search_type.get()
            term = search_term.get().lower()
            results = []
            
            if search_type_val == 1:  # Par ID
                if term.upper() in self.system.inventory:
                    results.append((term.upper(), self.system.inventory[term.upper()]))
            
            elif search_type_val == 2:  # Par nom
                for pid, product in self.system.inventory.items():
                    if term in product['name'].lower():
                        results.append((pid, product))
            
            elif search_type_val == 3:  # Par catégorie
                for pid, product in self.system.inventory.items():
                    if term in product['category'].lower():
                        results.append((pid, product))
            
            elif search_type_val == 4:  # Stock bas
                for pid, product in self.system.inventory.items():
                    if product['quantity'] <= product['min_stock']:
                        results.append((pid, product))
            
            # Afficher les résultats
            results_textbox.delete(1.0, tk.END)
            if not results:
                results_textbox.insert(tk.END, "❌ Aucun produit trouvé!")
                return
            
            results_textbox.insert(tk.END, f"📋 {len(results)} produits trouvés:\n\n")
            
            total_value = 0
            for pid, product in results:
                value = product['quantity'] * product['price']
                total_value += value
                
                status = "⚠️ BAS" if product['quantity'] <= product['min_stock'] else "OK"
                
                line = (f"{pid} - {product['name']}\n"
                       f"  Catégorie: {product['category']} | "
                       f"Stock: {product['quantity']} | "
                       f"Prix: {product['price']:.2f}€ | "
                       f"Valeur: {value:.2f}€ | "
                       f"Statut: {status}\n\n")
                results_textbox.insert(tk.END, line)
            
            results_textbox.insert(tk.END, f"\n💰 Valeur totale: {total_value:.2f}€")
        
        def filter_inventory():
            perform_search()
            # Filtrer aussi l'affichage principal
            if search_type.get() != 4:  # Pas pour "stock bas"
                self.refresh_display(search_term.get())
        
        # Boutons
        button_frame = ttk.Frame(dialog, padding="10")
        button_frame.pack(fill=tk.X)
        
        ttk.Button(button_frame, text="Rechercher", command=perform_search,
                  style="Accent.TButton").pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Filtrer l'inventaire", command=filter_inventory).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Fermer", command=dialog.destroy).pack(side=tk.RIGHT)
    
    def show_all_gui(self):
        """Afficher tout dans une fenêtre séparée"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Inventaire complet")
        dialog.geometry("900x600")
        dialog.transient(self.root)
        
        # Titre
        ttk.Label(dialog, text="INVENTAIRE COMPLET", font=self.title_font).pack(pady=10)
        
        # Treeview détaillé
        columns = ("ID", "Nom", "Catégorie", "Stock", "Prix", "Valeur", "Statut", "Stock min", "Ajouté le")
        tree = ttk.Treeview(dialog, columns=columns, show="headings", height=25)
        
        # Définir les colonnes
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100, anchor=tk.CENTER if col in ["Stock", "Prix", "Valeur", "Stock min"] else tk.W)
        
        # Ajouter les produits
        total_quantity = total_value = low_stock_count = 0
        
        for pid, product in sorted(self.system.inventory.items()):
            quantity = product['quantity']
            price = product['price']
            value = quantity * price
            total_quantity += quantity
            total_value += value
            
            if quantity == 0:
                status = "RUPTURE"
                tag = "out_of_stock"
            elif quantity <= product['min_stock']:
                status = "⚠️ BAS"
                tag = "low_stock"
                low_stock_count += 1
            else:
                status = "OK"
                tag = "normal"
            
            tree.insert("", tk.END, values=(
                pid,
                product['name'],
                product['category'],
                quantity,
                f"{price:.2f}€",
                f"{value:.2f}€",
                status,
                product['min_stock'],
                product['added_date']
            ), tags=(tag,))
        
        # Configurer les tags
        tree.tag_configure("low_stock", foreground="red")
        tree.tag_configure("out_of_stock", foreground="orange")
        
        # Barre de défilement
        scrollbar = ttk.Scrollbar(dialog, orient=tk.VERTICAL, command=tree.yview)
        tree.configure(yscrollcommand=scrollbar.set)
        
        # Pack
        tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y, pady=10)
        
        # Statistiques en bas
        stats_frame = ttk.Frame(dialog)
        stats_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        stats_text = (f"Total: {len(self.system.inventory)} produits | "
                     f"{total_quantity} unités | "
                     f"Valeur: {total_value:.2f}€ | "
                     f"Alertes: {low_stock_count}")
        ttk.Label(stats_frame, text=stats_text, font=self.bold_font).pack()
    
    def generate_reports_gui(self):
        """Interface pour les rapports"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Rapports statistiques")
        dialog.geometry("700x600")
        dialog.transient(self.root)
        
        # Notebook (onglets)
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Onglet 1: Aperçu général
        overview_frame = ttk.Frame(notebook)
        notebook.add(overview_frame, text="📊 Aperçu")
        
        overview_text = scrolledtext.ScrolledText(overview_frame, wrap=tk.WORD)
        overview_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Calculer les statistiques
        total_value = sum(p['quantity'] * p['price'] for p in self.system.inventory.values())
        total_items = sum(p['quantity'] for p in self.system.inventory.values())
        avg_price = sum(p['price'] for p in self.system.inventory.values()) / len(self.system.inventory) if self.system.inventory else 0
        
        overview_text.insert(tk.END, "📈 APERÇU GÉNÉRAL\n")
        overview_text.insert(tk.END, "="*50 + "\n\n")
        overview_text.insert(tk.END, f"• Nombre de produits: {len(self.system.inventory)}\n")
        overview_text.insert(tk.END, f"• Total d'articles: {total_items}\n")
        overview_text.insert(tk.END, f"• Valeur totale: {total_value:.2f}€\n")
        overview_text.insert(tk.END, f"• Prix moyen: {avg_price:.2f}€\n\n")
        
        # Onglet 2: Par catégorie
        category_frame = ttk.Frame(notebook)
        notebook.add(category_frame, text="🏷️ Catégories")
        
        category_text = scrolledtext.ScrolledText(category_frame, wrap=tk.WORD)
        category_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        category_stats = defaultdict(lambda: {'count': 0, 'value': 0, 'items': 0})
        for product in self.system.inventory.values():
            cat = product['category']
            category_stats[cat]['count'] += 1
            category_stats[cat]['value'] += product['quantity'] * product['price']
            category_stats[cat]['items'] += product['quantity']
        
        category_text.insert(tk.END, "📊 RÉPARTITION PAR CATÉGORIE\n")
        category_text.insert(tk.END, "="*50 + "\n\n")
        
        for cat, stats in category_stats.items():
            percentage = (stats['value'] / total_value * 100) if total_value > 0 else 0
            category_text.insert(tk.END, f"📁 {cat}:\n")
            category_text.insert(tk.END, f"   • Produits: {stats['count']}\n")
            category_text.insert(tk.END, f"   • Unités: {stats['items']}\n")
            category_text.insert(tk.END, f"   • Valeur: {stats['value']:.2f}€ ({percentage:.1f}%)\n\n")
        
        # Onglet 3: Top produits
        top_frame = ttk.Frame(notebook)
        notebook.add(top_frame, text="🏆 Top produits")
        
        top_text = scrolledtext.ScrolledText(top_frame, wrap=tk.WORD)
        top_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Top par valeur
        products_by_value = []
        for pid, product in self.system.inventory.items():
            value = product['quantity'] * product['price']
            products_by_value.append((pid, product['name'], value))
        
        products_by_value.sort(key=lambda x: x[2], reverse=True)
        
        top_text.insert(tk.END, "💰 TOP 5 PAR VALEUR\n")
        top_text.insert(tk.END, "="*50 + "\n\n")
        
        for i, (pid, name, value) in enumerate(products_by_value[:5], 1):
            top_text.insert(tk.END, f"{i}. {pid} - {name[:30]}\n")
            top_text.insert(tk.END, f"   Valeur: {value:.2f}€\n\n")
        
        # Top par quantité
        products_by_qty = sorted(self.system.inventory.items(), 
                                key=lambda x: x[1]['quantity'], 
                                reverse=True)[:5]
        
        top_text.insert(tk.END, "\n📦 TOP 5 PAR QUANTITÉ\n")
        top_text.insert(tk.END, "="*50 + "\n\n")
        
        for i, (pid, product) in enumerate(products_by_qty, 1):
            top_text.insert(tk.END, f"{i}. {pid} - {product['name'][:30]}\n")
            top_text.insert(tk.END, f"   Stock: {product['quantity']} unités\n\n")
        
        # Onglet 4: Alertes
        alerts_frame = ttk.Frame(notebook)
        notebook.add(alerts_frame, text="⚠️ Alertes")
        
        alerts_text = scrolledtext.ScrolledText(alerts_frame, wrap=tk.WORD)
        alerts_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        low_stock = [(pid, p) for pid, p in self.system.inventory.items() 
                    if p['quantity'] <= p['min_stock']]
        
        alerts_text.insert(tk.END, "⚠️  PRODUITS EN STOCK BAS\n")
        alerts_text.insert(tk.END, "="*50 + "\n\n")
        
        if low_stock:
            alerts_text.insert(tk.END, f"Nombre d'alertes: {len(low_stock)}\n\n")
            for pid, product in low_stock:
                alerts_text.insert(tk.END, f"• {pid} - {product['name']}\n")
                alerts_text.insert(tk.END, f"  Stock actuel: {product['quantity']}/{product['min_stock']}\n")
                alerts_text.insert(tk.END, f"  À commander: {max(0, product['min_stock'] * 2 - product['quantity'])}\n")
                alerts_text.insert(tk.END, f"  Coût estimé: {max(0, product['min_stock'] * 2 - product['quantity']) * product['price']:.2f}€\n\n")
        else:
            alerts_text.insert(tk.END, "✅ Aucune alerte - tous les stocks sont suffisants!\n")
        
        # Bouton d'export
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        def export_report():
            filename = f"rapport_inventaire_{datetime.datetime.now():%Y%m%d_%H%M%S}.txt"
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    # Récupérer tout le texte des onglets
                    f.write("RAPPORT D'INVENTAIRE\n")
                    f.write("="*50 + "\n\n")
                    
                    # Aperçu
                    f.write("APERÇU GÉNÉRAL:\n")
                    f.write(f"- Produits: {len(self.system.inventory)}\n")
                    f.write(f"- Unités totales: {total_items}\n")
                    f.write(f"- Valeur totale: {total_value:.2f}€\n")
                    f.write(f"- Prix moyen: {avg_price:.2f}€\n\n")
                    
                    # Catégories
                    f.write("RÉPARTITION PAR CATÉGORIE:\n")
                    for cat, stats in category_stats.items():
                        percentage = (stats['value'] / total_value * 100) if total_value > 0 else 0
                        f.write(f"- {cat}: {stats['count']} produits, {stats['items']} unités, "
                               f"{stats['value']:.2f}€ ({percentage:.1f}%)\n")
                    f.write("\n")
                    
                    # Alertes
                    f.write("ALERTES STOCK BAS:\n")
                    for pid, product in low_stock:
                        f.write(f"- {pid} - {product['name']}: {product['quantity']}/{product['min_stock']}\n")
                
                messagebox.showinfo("Export réussi", f"Rapport exporté vers {filename}")
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'export: {e}")
        
        ttk.Button(button_frame, text="📄 Exporter le rapport", command=export_report).pack(side=tk.RIGHT)
    
    def visualize_data_gui(self):
        """Interface pour la visualisation"""
        if not HAS_MATPLOTLIB:
            messagebox.showwarning("Matplotlib requis", 
                "Matplotlib n'est pas installé. Installez-le avec: pip install matplotlib")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("Visualisation des données")
        dialog.geometry("600x500")
        dialog.transient(self.root)
        
        ttk.Label(dialog, text="VISUALISATION DES DONNÉES", 
                 font=self.title_font).pack(pady=10)
        
        frame = ttk.Frame(dialog, padding="20")
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Choisissez le type de graphique:").pack(anchor=tk.W, pady=(0, 10))
        
        def create_chart(chart_type):
            dialog.destroy()
            
            # Lancer dans un thread séparé pour ne pas bloquer l'interface
            def plot():
                try:
                    if chart_type == 1:
                        # Top 10 par quantité
                        sorted_items = sorted(self.system.inventory.items(), 
                                            key=lambda x: x[1]['quantity'], 
                                            reverse=True)[:10]
                        
                        names = [item[1]['name'][:15] + "..." if len(item[1]['name']) > 15 
                                else item[1]['name'] for item in sorted_items]
                        quantities = [item[1]['quantity'] for item in sorted_items]
                        
                        plt.figure(figsize=(12, 6))
                        bars = plt.bar(names, quantities, color='skyblue')
                        plt.title('Top 10 des produits par niveau de stock', fontsize=16)
                        plt.xlabel('Produits')
                        plt.ylabel('Quantité en stock')
                        plt.xticks(rotation=45, ha='right')
                        
                        for bar in bars:
                            height = bar.get_height()
                            plt.text(bar.get_x() + bar.get_width()/2., height,
                                    f'{int(height)}', ha='center', va='bottom')
                        
                        plt.tight_layout()
                        plt.show()
                    
                    elif chart_type == 2:
                        # Répartition par catégorie
                        category_totals = defaultdict(int)
                        for product in self.system.inventory.values():
                            category_totals[product['category']] += product['quantity']
                        
                        labels = list(category_totals.keys())
                        sizes = list(category_totals.values())
                        
                        plt.figure(figsize=(8, 8))
                        plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
                        plt.title('Répartition des stocks par catégorie', fontsize=16)
                        plt.axis('equal')
                        plt.show()
                    
                    elif chart_type == 3:
                        # Valeur par produit
                        products_value = []
                        for pid, product in self.system.inventory.items():
                            value = product['quantity'] * product['price']
                            products_value.append((pid, product['name'], value))
                        
                        products_value.sort(key=lambda x: x[2], reverse=True)[:10]
                        
                        names = [item[1][:15] + "..." if len(item[1]) > 15 
                                else item[1] for item in products_value]
                        values = [item[2] for item in products_value]
                        
                        plt.figure(figsize=(12, 6))
                        bars = plt.bar(names, values, color='lightgreen')
                        plt.title('Top 10 des produits par valeur totale', fontsize=16)
                        plt.xlabel('Produits')
                        plt.ylabel('Valeur (€)')
                        plt.xticks(rotation=45, ha='right')
                        
                        for bar in bars:
                            height = bar.get_height()
                            plt.text(bar.get_x() + bar.get_width()/2., height,
                                    f'{height:.0f}€', ha='center', va='bottom')
                        
                        plt.tight_layout()
                        plt.show()
                
                except Exception as e:
                    messagebox.showerror("Erreur", f"Erreur lors de la création du graphique: {e}")
            
            # Lancer le graphique dans un thread séparé
            thread = threading.Thread(target=plot)
            thread.daemon = True
            thread.start()
        
        # Boutons pour les différents graphiques
        ttk.Button(frame, text="📊 Niveaux de stock (Top 10)", 
                  command=lambda: create_chart(1),
                  width=30).pack(pady=10)
        
        ttk.Button(frame, text="🥧 Répartition par catégorie", 
                  command=lambda: create_chart(2),
                  width=30).pack(pady=10)
        
        ttk.Button(frame, text="💰 Valeur par produit (Top 10)", 
                  command=lambda: create_chart(3),
                  width=30).pack(pady=10)
        
        # Bouton de visualisation textuelle
        def show_text_visualization():
            dialog.destroy()
            text_dialog = tk.Toplevel(self.root)
            text_dialog.title("Visualisation textuelle")
            text_dialog.geometry("800x600")
            
            text_widget = scrolledtext.ScrolledText(text_dialog, wrap=tk.WORD)
            text_widget.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
            
            # Générer la visualisation textuelle
            output = "📊 VISUALISATION TEXTUELLE\n"
            output += "="*60 + "\n\n"
            
            # Top 10 par stock
            sorted_items = sorted(self.system.inventory.items(), 
                                key=lambda x: x[1]['quantity'], 
                                reverse=True)[:10]
            
            output += "TOP 10 PAR NIVEAU DE STOCK:\n"
            output += "-"*60 + "\n"
            
            max_qty = max(p['quantity'] for _, p in sorted_items) if sorted_items else 1
            
            for pid, product in sorted_items:
                qty = product['quantity']
                bar_length = int((qty / max_qty) * 50)
                bar = "█" * bar_length
                output += f"{pid:<6} {product['name'][:20]:<20} [{bar:<50}] {qty:>4}\n"
            
            output += "\n\n📈 RÉPARTITION PAR CATÉGORIE:\n"
            output += "-"*60 + "\n"
            
            category_totals = defaultdict(int)
            for product in self.system.inventory.values():
                category_totals[product['category']] += product['quantity']
            
            total = sum(category_totals.values())
            
            for category, qty in sorted(category_totals.items(), 
                                       key=lambda x: x[1], reverse=True):
                percentage = (qty / total * 100) if total > 0 else 0
                bar_length = int(percentage / 2)
                bar = "▓" * bar_length + "░" * (50 - bar_length)
                output += f"{category:<15} {qty:>4} ({percentage:5.1f}%)\n"
                output += f"               [{bar}]\n"
            
            text_widget.insert(tk.END, output)
            text_widget.config(state=tk.DISABLED)
        
        ttk.Button(frame, text="📝 Visualisation textuelle", 
                  command=show_text_visualization,
                  width=30).pack(pady=20)
    
    def delete_product_gui(self):
        """Interface pour supprimer un produit"""
        pid = self.get_selected_product()
        if not pid or pid not in self.system.inventory:
            pid = simpledialog.askstring("Supprimer", "ID du produit à supprimer:", parent=self.root)
        
        if not pid or pid not in self.system.inventory:
            messagebox.showerror("Erreur", "Produit non trouvé!")
            return
        
        product = self.system.inventory[pid]
        
        confirm = messagebox.askyesno("Confirmation", 
            f"Êtes-vous sûr de vouloir supprimer le produit {pid}?\n"
            f"Nom: {product['name']}\n"
            f"Stock: {product['quantity']} unités\n"
            f"Valeur: {product['quantity'] * product['price']:.2f}€")
        
        if confirm:
            del self.system.inventory[pid]
            self.system.log_transaction(pid, "SUPPRESSION", 0, f"Produit supprimé: {product['name']}")
            messagebox.showinfo("Succès", f"Produit {pid} supprimé avec succès!")
            self.refresh_display()
    
    def system_settings_gui(self):
        """Interface pour les paramètres"""
        dialog = tk.Toplevel(self.root)
        dialog.title("Paramètres du système")
        dialog.geometry("500x400")
        dialog.transient(self.root)
        dialog.grab_set()
        
        notebook = ttk.Notebook(dialog)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Onglet 1: Paramètres généraux
        general_frame = ttk.Frame(notebook)
        notebook.add(general_frame, text="Général")
        
        ttk.Label(general_frame, text="Seuil d'alerte stock bas:").pack(anchor=tk.W, padx=20, pady=(20, 5))
        threshold_var = tk.StringVar(value=str(self.system.low_stock_threshold))
        threshold_entry = ttk.Entry(general_frame, textvariable=threshold_var, width=10)
        threshold_entry.pack(anchor=tk.W, padx=20)
        
        # Onglet 2: Catégories
        categories_frame = ttk.Frame(notebook)
        notebook.add(categories_frame, text="Catégories")
        
        categories_listbox = tk.Listbox(categories_frame, height=10)
        categories_listbox.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        for cat in self.system.categories:
            categories_listbox.insert(tk.END, cat)
        
        categories_buttons = ttk.Frame(categories_frame)
        categories_buttons.pack(fill=tk.X, padx=20, pady=(0, 20))
        
        def add_category():
            new_cat = simpledialog.askstring("Nouvelle catégorie", "Nom de la nouvelle catégorie:")
            if new_cat and new_cat not in self.system.categories:
                self.system.categories.append(new_cat)
                categories_listbox.insert(tk.END, new_cat)
        
        def remove_category():
            selection = categories_listbox.curselection()
            if selection:
                cat = categories_listbox.get(selection[0])
                if messagebox.askyesno("Confirmation", f"Supprimer la catégorie '{cat}'?"):
                    self.system.categories.remove(cat)
                    categories_listbox.delete(selection[0])
        
        ttk.Button(categories_buttons, text="Ajouter", command=add_category).pack(side=tk.LEFT)
        ttk.Button(categories_buttons, text="Supprimer", command=remove_category).pack(side=tk.LEFT, padx=5)
        
        # Onglet 3: Journal
        log_frame = ttk.Frame(notebook)
        notebook.add(log_frame, text="Journal")
        
        log_text = scrolledtext.ScrolledText(log_frame, wrap=tk.WORD)
        log_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        try:
            if os.path.exists(self.system.log_file):
                with open(self.system.log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                if lines:
                    # Afficher les 50 dernières lignes
                    for line in lines[-50:]:
                        log_text.insert(tk.END, line)
                else:
                    log_text.insert(tk.END, "Aucune transaction enregistrée.")
            else:
                log_text.insert(tk.END, "Fichier journal vide.")
        except Exception as e:
            log_text.insert(tk.END, f"Erreur lors de la lecture: {e}")
        
        log_text.config(state=tk.DISABLED)
        
        # Boutons d'action
        button_frame = ttk.Frame(dialog)
        button_frame.pack(fill=tk.X, padx=10, pady=(0, 10))
        
        def save_settings():
            try:
                new_threshold = int(threshold_var.get())
                if new_threshold > 0:
                    self.system.low_stock_threshold = new_threshold
                    messagebox.showinfo("Succès", "Paramètres sauvegardés!")
                    dialog.destroy()
                else:
                    messagebox.showerror("Erreur", "Le seuil doit être positif!")
            except ValueError:
                messagebox.showerror("Erreur", "Veuillez entrer un nombre valide!")
        
        ttk.Button(button_frame, text="Sauvegarder", command=save_settings,
                  style="Accent.TButton").pack(side=tk.RIGHT, padx=5)
        ttk.Button(button_frame, text="Annuler", command=dialog.destroy).pack(side=tk.RIGHT)
    
    def save_data_gui(self):
        """Sauvegarder les données"""
        self.system.save_data()
        messagebox.showinfo("Sauvegarde", "Données sauvegardées avec succès!")


# ═══════════════════════════════════════════════════════════════════════════════
# LE CODE ORIGINAL DE L'INVENTAIRE (NON MODIFIÉ) EST CI-DESSOUS
# ═══════════════════════════════════════════════════════════════════════════════

class InventorySystem:
    def __init__(self):
        self.inventory = {}  # Dictionnaire principal
        self.transactions = []
        self.data_file = "inventory_data.json"
        self.log_file = "transactions.log"
        
        # Configuration
        self.low_stock_threshold = 5
        self.categories = ["Électronique", "Alimentation", "Vêtements", "Bureau", "Divers"]
        
        # Charger les données existantes
        self.load_data()
    
    def load_data(self):
        """Charger l'inventaire depuis le fichier JSON"""
        try:
            if os.path.exists(self.data_file):
                with open(self.data_file, 'r', encoding='utf-8') as f:
                    self.inventory = json.load(f)
                print(f"✓ Inventaire chargé ({len(self.inventory)} produits)")
            else:
                print("✓ Nouvel inventaire créé")
        except Exception as e:
            print(f"Erreur lors du chargement: {e}")
            self.inventory = {}
    
    def save_data(self):
        """Sauvegarder l'inventaire dans le fichier JSON"""
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(self.inventory, f, indent=4, ensure_ascii=False)
            print("✓ Données sauvegardées")
        except Exception as e:
            print(f"Erreur lors de la sauvegarde: {e}")
    
    def log_transaction(self, product_id, action, quantity, details=""):
        """Journaliser une transaction"""
        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"{timestamp} | {product_id} | {action} | {quantity} | {details}"
        self.transactions.append(log_entry)
        
        # Sauvegarder dans le fichier log
        try:
            with open(self.log_file, 'a', encoding='utf-8') as f:
                f.write(log_entry + "\n")
        except:
            pass
    
    def generate_id(self):
        """Générer un ID unique pour un nouveau produit"""
        if not self.inventory:
            return "P001"
        
        # Trouver le plus grand ID numérique existant
        max_id = 0
        for pid in self.inventory.keys():
            if pid.startswith("P"):
                try:
                    num = int(pid[1:])
                    max_id = max(max_id, num)
                except:
                    pass
        
        return f"P{max_id + 1:03d}"
    
    def add_product(self):
        """Ajouter un nouveau produit"""
        print("\n" + "="*50)
        print("AJOUTER UN NOUVEAU PRODUIT")
        print("="*50)
        
        # Générer ID automatique ou manuel
        auto_id = self.generate_id()
        use_auto = input(f"Utiliser l'ID automatique ({auto_id}) ? (o/n): ").lower()
        
        if use_auto == 'o':
            product_id = auto_id
        else:
            product_id = input("ID du produit (ex: P001): ").upper()
            if product_id in self.inventory:
                print("❌ Cet ID existe déjà!")
                return
        
        name = input("Nom du produit: ")
        
        # Catégorie avec menu
        print("\nCatégories disponibles:")
        for i, cat in enumerate(self.categories, 1):
            print(f"  {i}. {cat}")
        print(f"  {len(self.categories)+1}. Nouvelle catégorie")
        
        cat_choice = input(f"Choix (1-{len(self.categories)+1}): ")
        try:
            choice_num = int(cat_choice)
            if 1 <= choice_num <= len(self.categories):
                category = self.categories[choice_num-1]
            else:
                category = input("Nouvelle catégorie: ")
                if category not in self.categories:
                    self.categories.append(category)
        except:
            category = input("Catégorie: ")
        
        # Quantité et prix
        while True:
            try:
                quantity = int(input("Quantité initiale: "))
                price = float(input("Prix unitaire: "))
                min_stock = int(input("Stock minimum (alerte): "))
                break
            except ValueError:
                print("❌ Veuillez entrer un nombre valide!")
        
        # Créer l'entrée dans l'inventaire
        self.inventory[product_id] = {
            'name': name,
            'quantity': quantity,
            'price': price,
            'category': category,
            'min_stock': min_stock,
            'added_date': datetime.datetime.now().strftime("%Y-%m-%d"),
            'last_updated': datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        self.log_transaction(product_id, "AJOUT", quantity, f"Nouveau: {name}")
        print(f"\n✅ Produit {product_id} ajouté avec succès!")
    
    def update_quantity(self):
        """Mettre à jour la quantité d'un produit"""
        print("\n" + "="*50)
        print("MISE À JOUR DE QUANTITÉ")
        print("="*50)
        
        product_id = input("ID du produit: ").upper()
        
        if product_id not in self.inventory:
            print("❌ Produit non trouvé!")
            return
        
        product = self.inventory[product_id]
        print(f"\nProduit: {product['name']}")
        print(f"Stock actuel: {product['quantity']}")
        print(f"Prix: {product['price']:.2f}€")
        
        print("\nType de mise à jour:")
        print("1. Vente (réduire le stock)")
        print("2. Réapprovisionnement (augmenter le stock)")
        print("3. Ajustement manuel")
        
        choice = input("Choix (1-3): ")
        
        try:
            amount = int(input("Quantité: "))
            if choice == '1':
                if amount > product['quantity']:
                    print("❌ Quantité insuffisante en stock!")
                    return
                product['quantity'] -= amount
                action = "VENTE"
                details = f"Vendu {amount} unités"
            elif choice == '2':
                product['quantity'] += amount
                action = "RÉAPPRO"
                details = f"Ajouté {amount} unités"
            else:
                product['quantity'] = amount
                action = "AJUSTEMENT"
                details = f"Stock ajusté à {amount}"
            
            product['last_updated'] = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.log_transaction(product_id, action, amount, details)
            
            print(f"\n✅ Stock mis à jour: {product['quantity']} unités")
            
            # Vérifier l'alerte stock bas
            if product['quantity'] <= product['min_stock']:
                print(f"⚠️  ALERTE: Stock bas ({product['quantity']}/{product['min_stock']})")
        
        except ValueError:
            print("❌ Veuillez entrer un nombre valide!")
    
    def search_product(self):
        """Rechercher un produit"""
        print("\n" + "="*50)
        print("RECHERCHE DE PRODUIT")
        print("="*50)
        
        print("Modes de recherche:")
        print("1. Par ID")
        print("2. Par nom (recherche partielle)")
        print("3. Par catégorie")
        print("4. Stock bas")
        
        choice = input("Choix (1-4): ")
        results = []
        
        if choice == '1':
            product_id = input("ID du produit: ").upper()
            if product_id in self.inventory:
                results = [(product_id, self.inventory[product_id])]
        
        elif choice == '2':
            search_term = input("Nom ou partie du nom: ").lower()
            for pid, product in self.inventory.items():
                if search_term in product['name'].lower():
                    results.append((pid, product))
        
        elif choice == '3':
            print("\nCatégories disponibles:")
            for i, cat in enumerate(self.categories, 1):
                print(f"  {i}. {cat}")
            
            try:
                cat_idx = int(input("Numéro de catégorie: ")) - 1
                if 0 <= cat_idx < len(self.categories):
                    target_cat = self.categories[cat_idx]
                    for pid, product in self.inventory.items():
                        if product['category'] == target_cat:
                            results.append((pid, product))
            except:
                print("❌ Choix invalide!")
        
        elif choice == '4':
            for pid, product in self.inventory.items():
                if product['quantity'] <= product['min_stock']:
                    results.append((pid, product))
        
        # Afficher les résultats
        if not results:
            print("❌ Aucun produit trouvé!")
            return
        
        print(f"\n📋 Résultats ({len(results)} produits):")
        print("-"*80)
        print(f"{'ID':<8} {'NOM':<25} {'CATÉGORIE':<15} {'STOCK':<8} {'PRIX':<10} {'VALEUR':<12}")
        print("-"*80)
        
        total_value = 0
        for pid, product in results:
            value = product['quantity'] * product['price']
            total_value += value
            print(f"{pid:<8} {product['name'][:24]:<25} {product['category'][:14]:<15} "
                  f"{product['quantity']:<8} {product['price']:<10.2f}€ {value:<12.2f}€")
        
        print("-"*80)
        print(f"Valeur totale des résultats: {total_value:.2f}€")
    
    def show_all_products(self):
        """Afficher tous les produits"""
        if not self.inventory:
            print("❌ L'inventaire est vide!")
            return
        
        print("\n" + "="*80)
        print("INVENTAIRE COMPLET")
        print("="*80)
        print(f"{'ID':<8} {'NOM':<25} {'CATÉGORIE':<15} {'STOCK':<8} {'PRIX':<10} {'VALEUR':<12} {'STATUT':<10}")
        print("-"*80)
        
        total_quantity = 0
        total_value = 0
        low_stock_count = 0
        
        # Trier par ID
        sorted_items = sorted(self.inventory.items())
        
        for pid, product in sorted_items:
            quantity = product['quantity']
            price = product['price']
            value = quantity * price
            total_quantity += quantity
            total_value += value
            
            # Déterminer le statut
            if quantity == 0:
                status = "RUPTURE"
            elif quantity <= product['min_stock']:
                status = "⚠️ BAS"
                low_stock_count += 1
            else:
                status = "OK"
            
            print(f"{pid:<8} {product['name'][:24]:<25} {product['category'][:14]:<15} "
                  f"{quantity:<8} {price:<10.2f}€ {value:<12.2f}€ {status:<10}")
        
        print("="*80)
        print(f"TOTAL: {len(self.inventory)} produits, {total_quantity} unités, "
              f"Valeur totale: {total_value:.2f}€")
        print(f"Alertes stock bas: {low_stock_count} produit(s)")
    
    def generate_reports(self):
        """Générer des rapports statistiques"""
        if not self.inventory:
            print("❌ L'inventaire est vide!")
            return
        
        print("\n" + "="*50)
        print("RAPPORTS STATISTIQUES")
        print("="*50)
        
        # Calculs de base
        total_value = sum(p['quantity'] * p['price'] for p in self.inventory.values())
        total_items = sum(p['quantity'] for p in self.inventory.values())
        avg_price = sum(p['price'] for p in self.inventory.values()) / len(self.inventory)
        
        print(f"\n📊 Aperçu général:")
        print(f"  • Nombre de produits: {len(self.inventory)}")
        print(f"  • Total d'articles: {total_items}")
        print(f"  • Valeur totale: {total_value:.2f}€")
        print(f"  • Prix moyen: {avg_price:.2f}€")
        
        # Par catégorie
        print(f"\n📊 Répartition par catégorie:")
        category_stats = defaultdict(lambda: {'count': 0, 'value': 0, 'items': 0})
        
        for product in self.inventory.values():
            cat = product['category']
            category_stats[cat]['count'] += 1
            category_stats[cat]['value'] += product['quantity'] * product['price']
            category_stats[cat]['items'] += product['quantity']
        
        for cat, stats in category_stats.items():
            percentage = (stats['value'] / total_value * 100) if total_value > 0 else 0
            print(f"  • {cat}: {stats['count']} produits, "
                  f"{stats['items']} unités, {stats['value']:.2f}€ ({percentage:.1f}%)")
        
        # Top 5 produits par valeur
        print(f"\n📊 Top 5 produits par valeur:")
        products_by_value = []
        for pid, product in self.inventory.items():
            value = product['quantity'] * product['price']
            products_by_value.append((pid, product['name'], value))
        
        products_by_value.sort(key=lambda x: x[2], reverse=True)
        
        for i, (pid, name, value) in enumerate(products_by_value[:5], 1):
            print(f"  {i}. {pid} - {name[:30]}: {value:.2f}€")
        
        # Stock bas
        low_stock = [(pid, p) for pid, p in self.inventory.items() 
                    if p['quantity'] <= p['min_stock']]
        
        if low_stock:
            print(f"\n⚠️  PRODUITS EN STOCK BAS ({len(low_stock)}):")
            for pid, product in low_stock:
                print(f"  • {pid} - {product['name']}: {product['quantity']}/{product['min_stock']}")
        
        # Suggestions de réapprovisionnement
        print(f"\n💡 SUGGESTIONS:")
        for pid, product in self.inventory.items():
            if product['quantity'] < product['min_stock'] * 1.5:  # Seuil de suggestion
                needed = max(0, product['min_stock'] * 2 - product['quantity'])
                if needed > 0:
                    print(f"  • {pid}: Commander {needed} unités (coût: {needed * product['price']:.2f}€)")
    
    def visualize_data(self):
        """Visualiser les données avec des graphiques"""
        if not HAS_MATPLOTLIB:
            print("❌ Matplotlib n'est pas installé.")
            print("Installez-le avec: pip install matplotlib")
            return
        
        if not self.inventory:
            print("❌ L'inventaire est vide!")
            return
        
        print("\n" + "="*50)
        print("VISUALISATION DES DONNÉES")
        print("="*50)
        
        print("\nTypes de graphiques:")
        print("1. Niveaux de stock (top 10)")
        print("2. Répartition par catégorie")
        print("3. Valeur par produit")
        
        choice = input("Choix (1-3): ")
        
        if choice == '1':
            # Top 10 par quantité
            sorted_items = sorted(self.inventory.items(), 
                                 key=lambda x: x[1]['quantity'], 
                                 reverse=True)[:10]
            
            names = [item[1]['name'][:15] + "..." if len(item[1]['name']) > 15 
                    else item[1]['name'] for item in sorted_items]
            quantities = [item[1]['quantity'] for item in sorted_items]
            
            plt.figure(figsize=(12, 6))
            bars = plt.bar(names, quantities, color='skyblue')
            plt.title('Top 10 des produits par niveau de stock', fontsize=16)
            plt.xlabel('Produits')
            plt.ylabel('Quantité en stock')
            plt.xticks(rotation=45, ha='right')
            
            # Ajouter les valeurs sur les barres
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'{int(height)}', ha='center', va='bottom')
            
            plt.tight_layout()
            plt.show()
        
        elif choice == '2':
            # Répartition par catégorie
            category_totals = defaultdict(int)
            for product in self.inventory.values():
                category_totals[product['category']] += product['quantity']
            
            labels = list(category_totals.keys())
            sizes = list(category_totals.values())
            
            plt.figure(figsize=(8, 8))
            plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
            plt.title('Répartition des stocks par catégorie', fontsize=16)
            plt.axis('equal')
            plt.show()
        
        elif choice == '3':
            # Valeur par produit (top 10)
            products_value = []
            for pid, product in self.inventory.items():
                value = product['quantity'] * product['price']
                products_value.append((pid, product['name'], value))
            
            products_value.sort(key=lambda x: x[2], reverse=True)[:10]
            
            names = [item[1][:15] + "..." if len(item[1]) > 15 
                    else item[1] for item in products_value]
            values = [item[2] for item in products_value]
            
            plt.figure(figsize=(12, 6))
            bars = plt.bar(names, values, color='lightgreen')
            plt.title('Top 10 des produits par valeur totale', fontsize=16)
            plt.xlabel('Produits')
            plt.ylabel('Valeur (€)')
            plt.xticks(rotation=45, ha='right')
            
            for bar in bars:
                height = bar.get_height()
                plt.text(bar.get_x() + bar.get_width()/2., height,
                        f'{height:.0f}€', ha='center', va='bottom')
            
            plt.tight_layout()
            plt.show()
        
        else:
            print("❌ Choix invalide!")
    
    def delete_product(self):
        """Supprimer un produit"""
        print("\n" + "="*50)
        print("SUPPRIMER UN PRODUIT")
        print("="*50)
        
        product_id = input("ID du produit à supprimer: ").upper()
        
        if product_id not in self.inventory:
            print("❌ Produit non trouvé!")
            return
        
        product = self.inventory[product_id]
        print(f"\nProduit trouvé: {product['name']}")
        print(f"Stock: {product['quantity']} unités")
        print(f"Valeur: {product['quantity'] * product['price']:.2f}€")
        
        confirm = input(f"\nÊtes-vous sûr de vouloir supprimer {product_id} ? (o/N): ").lower()
        
        if confirm == 'o':
            del self.inventory[product_id]
            self.log_transaction(product_id, "SUPPRESSION", 0, f"Produit supprimé: {product['name']}")
            print(f"✅ Produit {product_id} supprimé avec succès!")
        else:
            print("❌ Suppression annulée.")
    
    def system_settings(self):
        """Modifier les paramètres du système"""
        print("\n" + "="*50)
        print("PARAMÈTRES DU SYSTÈME")
        print("="*50)
        
        print(f"1. Seuil d'alerte stock bas (actuel: {self.low_stock_threshold})")
        print("2. Gérer les catégories")
        print("3. Sauvegarde manuelle")
        print("4. Afficher le journal des transactions")
        
        choice = input("Choix (1-4): ")
        
        if choice == '1':
            try:
                new_threshold = int(input("Nouveau seuil: "))
                if new_threshold > 0:
                    self.low_stock_threshold = new_threshold
                    print(f"✅ Seuil mis à jour: {new_threshold}")
                else:
                    print("❌ Le seuil doit être positif!")
            except ValueError:
                print("❌ Veuillez entrer un nombre valide!")
        
        elif choice == '2':
            print("\nCatégories actuelles:")
            for i, cat in enumerate(self.categories, 1):
                print(f"  {i}. {cat}")
            
            print("\nOptions:")
            print("  a. Ajouter une catégorie")
            print("  d. Supprimer une catégorie")
            sub_choice = input("Choix (a/d): ").lower()
            
            if sub_choice == 'a':
                new_cat = input("Nouvelle catégorie: ")
                if new_cat and new_cat not in self.categories:
                    self.categories.append(new_cat)
                    print(f"✅ Catégorie '{new_cat}' ajoutée!")
                else:
                    print("❌ Catégorie invalide ou déjà existante!")
            
            elif sub_choice == 'd':
                try:
                    cat_num = int(input("Numéro de catégorie à supprimer: "))
                    if 1 <= cat_num <= len(self.categories):
                        removed = self.categories.pop(cat_num-1)
                        print(f"✅ Catégorie '{removed}' supprimée!")
                    else:
                        print("❌ Numéro invalide!")
                except ValueError:
                    print("❌ Veuillez entrer un nombre valide!")
        
        elif choice == '3':
            self.save_data()
        
        elif choice == '4':
            print("\n" + "="*80)
            print("JOURNAL DES TRANSACTIONS")
            print("="*80)
            
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    lines = f.readlines()
                
                if lines:
                    # Afficher les 20 dernières transactions
                    for line in lines[-20:]:
                        print(line.strip())
                else:
                    print("Aucune transaction enregistrée.")
            except FileNotFoundError:
                print("Fichier journal vide.")
    
    def main_menu(self):
        """Menu principal"""
        while True:
            print("\n" + "="*60)
            print(" SMART INVENTORY MANAGEMENT SYSTEM ".center(60, "★"))
            print("="*60)
            
            print(f"\n📊 Inventaire: {len(self.inventory)} produits | "
                  f"Alertes: {sum(1 for p in self.inventory.values() if p['quantity'] <= p['min_stock'])}")
            
            print("\nMENU PRINCIPAL:")
            print(" 1. 📥 Ajouter un produit")
            print(" 2. 📤 Mettre à jour la quantité (vente/réappro)")
            print(" 3. 🔍 Rechercher un produit")
            print(" 4. 📋 Afficher tous les produits")
            print(" 5. 📊 Générer des rapports")
            print(" 6. 📈 Visualiser les données")
            print(" 7. 🗑️  Supprimer un produit")
            print(" 8. ⚙️  Paramètres du système")
            print(" 9. 💾 Sauvegarder et quitter")
            
            print("-"*60)
            choice = input("Votre choix (1-9): ")
            
            if choice == '1':
                self.add_product()
            elif choice == '2':
                self.update_quantity()
            elif choice == '3':
                self.search_product()
            elif choice == '4':
                self.show_all_products()
            elif choice == '5':
                self.generate_reports()
            elif choice == '6':
                self.visualize_data()
            elif choice == '7':
                self.delete_product()
            elif choice == '8':
                self.system_settings()
            elif choice == '9':
                self.save_data()
                print("\n" + "="*60)
                print(" MERCI D'AVOIR UTILISÉ LE SYSTÈME ".center(60, "★"))
                print("Données sauvegardées avec succès!")
                print("="*60)
                break
            else:
                print("❌ Choix invalide! Veuillez choisir 1-9.")


# ═══════════════════════════════════════════════════════════════════════════════
# POINT D'ENTRÉE PRINCIPAL - CHOIX ENTRE INTERFACE GRAPHIQUE OU CONSOLE
# ═══════════════════════════════════════════════════════════════════════════════

def main():
    """Fonction principale avec choix d'interface"""
    print("="*70)
    print(" SMART INVENTORY MANAGEMENT SYSTEM ".center(70, "★"))
    print("="*70)
    print("\nChoisissez le mode d'interface:")
    print("  1. Interface graphique (Tkinter)")
    print("  2. Interface console (texte)")
    print("\n" + "-"*70)
    
    choice = input("Votre choix (1 ou 2): ")
    
    if choice == '1':
        # Interface graphique
        root = tk.Tk()
        app = InventorySystemGUI(root)
        root.mainloop()
    else:
        # Interface console (code original)
        print("\n" + "="*70)
        print(" MODE CONSOLE ".center(70))
        print("="*70)
        system = InventorySystem()
        system.main_menu()

if __name__ == "__main__":
    main()