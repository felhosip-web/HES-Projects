import React, { useState, useMemo } from 'react';
import { Transaction, Category } from '../types';
import { LucideIcon } from './LucideIcon';
import { Search, Filter, Trash2, Calendar, FileText, Banknote, CreditCard, SendToBack } from 'lucide-react';
import { useTranslation } from '../i18n';

interface TransactionListProps {
  transactions: Transaction[];
  categories: Category[];
  onDeleteTransaction: (id: string) => void;
  onAddTransaction?: (initialCategory: string, initialDate: string) => void;
}

export const TransactionList: React.FC<TransactionListProps> = ({
  transactions,
  categories,
  onDeleteTransaction,
  onAddTransaction,
}) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [filterType, setFilterType] = useState<'all' | 'income' | 'expense'>('all');
  const [filterCategory, setFilterCategory] = useState('all');
  const [sortBy, setSortBy] = useState<'date-desc' | 'date-asc' | 'amount-desc' | 'amount-asc'>('date-desc');
  const [viewMode, setViewMode] = useState<'list' | 'table'>('list');
  const { t, language } = useTranslation();

  // Format currency helper
  const formatCurrency = (val: number) => {
    return new Intl.NumberFormat(language === 'hu' ? 'hu-HU' : 'en-US', { style: 'currency', currency: 'HUF', maximumFractionDigits: 0 }).format(val);
  };

  const getMonthName = (dateString: string) => {
    const d = new Date(dateString);
    if (isNaN(d.getTime())) return t('month_unknown');
    return new Intl.DateTimeFormat('hu-HU', { year: 'numeric', month: 'long' }).format(d);
  };

  const getPaymentIcon = (method?: 'cash' | 'card' | 'transfer') => {
    switch (method) {
      case 'cash': return <Banknote size={14} className="text-emerald-400" />;
      case 'card': return <CreditCard size={14} className="text-blue-400" />;
      case 'transfer': return <SendToBack size={14} className="text-purple-400" />;
      default: return null;
    }
  };

  const getPaymentName = (method?: 'cash' | 'card' | 'transfer') => {
    switch (method) {
      case 'cash': return t('payment_cash');
      case 'card': return t('payment_card');
      case 'transfer': return t('payment_transfer');
      default: return '';
    }
  };

  // Filter and sort transactions

  // Extract unique months in YYYY-MM format and group by category for Table View
  const { tableMonths, tableData } = useMemo(() => {
    const monthsSet = new Set<string>();
    const data: Record<string, Record<string, Transaction[]>> = {};

    categories.forEach(cat => {
        data[cat.name] = {};
    });

    transactions.forEach(tx => {
      const monthStr = tx.date.substring(0, 7); // YYYY-MM
      monthsSet.add(monthStr);
      if (!data[tx.category]) data[tx.category] = {};
      if (!data[tx.category][monthStr]) data[tx.category][monthStr] = [];
      data[tx.category][monthStr].push(tx);
    });

    const sortedMonths = Array.from(monthsSet).sort((a, b) => b.localeCompare(a));
    return { tableMonths: sortedMonths, tableData: data };
  }, [transactions, categories]);

  const groupedTransactions = useMemo(() => {
    let result = [...transactions];

    // Search term filter
    if (searchTerm.trim() !== '') {
      const term = searchTerm.toLowerCase();
      result = result.filter(
        (t) =>
          t.description.toLowerCase().includes(term) ||
          (t.notes && t.notes.toLowerCase().includes(term))
      );
    }

    // Type filter
    if (filterType !== 'all') {
      result = result.filter((t) => t.type === filterType);
    }

    // Category filter
    if (filterCategory !== 'all') {
      result = result.filter((t) => t.category === filterCategory);
    }

    // Sorting
    result.sort((a, b) => {
      if (sortBy === 'date-desc') return b.date.localeCompare(a.date);
      if (sortBy === 'date-asc') return a.date.localeCompare(b.date);
      if (sortBy === 'amount-desc') return b.amount - a.amount;
      if (sortBy === 'amount-asc') return a.amount - b.amount;
      return 0;
    });

    // Grouping by month
    const groups: Record<string, Transaction[]> = {};
    result.forEach(tx => {
      const month = getMonthName(tx.date);
      if (!groups[month]) {
        groups[month] = [];
      }
      groups[month].push(tx);
    });

    return groups;
  }, [transactions, searchTerm, filterType, filterCategory, sortBy]);

  return (
    <div id="transaction_list_card" className="bg-slate-900 border border-slate-800 rounded-2xl p-4 sm:p-6 shadow-sm">
      {/* Search and Filters Header */}

      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 mb-6">
        <div>
          <h3 className="font-semibold text-slate-100 text-lg">{t('tx_list_history')}</h3>
          <p className="text-xs text-slate-400">{t('tx_list_all_items')}: <span className="font-bold text-emerald-400">{transactions.length}</span></p>
        </div>
        <div className="flex bg-slate-950 border border-slate-800 rounded-lg p-1">
          <button
            onClick={() => setViewMode('list')}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-colors ${viewMode === 'list' ? 'bg-slate-800 text-emerald-400' : 'text-slate-500 hover:text-slate-300'}`}
          >
            Lista
          </button>
          <button
            onClick={() => setViewMode('table')}
            className={`px-3 py-1.5 text-xs font-semibold rounded-md transition-colors ${viewMode === 'table' ? 'bg-slate-800 text-emerald-400' : 'text-slate-500 hover:text-slate-300'}`}
          >
            Táblázat
          </button>
        </div>
      </div>


      {/* Filter Control Bar */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3 mb-6">
        {/* Search */}
        <div className="relative">
          <span className="absolute left-3.5 top-1/2 -translate-y-1/2 text-slate-500">
            <Search size={16} />
          </span>
          <input
            type="text"
            placeholder={t('tx_list_search_placeholder')}
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full bg-slate-950 text-slate-100 border border-slate-800 rounded-xl pl-10 pr-4 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500/80"
          />
        </div>

        {/* Type Filter */}
        <div className="relative">
          <select
            value={filterType}
            onChange={(e: any) => setFilterType(e.target.value)}
            className="w-full bg-slate-950 text-slate-300 border border-slate-800 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500/80 appearance-none cursor-pointer"
          >
            <option value="all">{t('tx_list_all_types')}</option>
            <option value="expense">{t('tx_list_expenses')}</option>
            <option value="income">{t('tx_list_income')}</option>
          </select>
        </div>

        {/* Category Filter */}
        <div className="relative">
          <select
            value={filterCategory}
            onChange={(e) => setFilterCategory(e.target.value)}
            className="w-full bg-slate-950 text-slate-300 border border-slate-800 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500/80 appearance-none cursor-pointer"
          >
            <option value="all">{t('tx_list_all_categories')}</option>
            {categories.map((c) => (
              <option key={c.name} value={c.name}>
                {c.name}
              </option>
            ))}
          </select>
        </div>

        {/* Sorting selection */}
        <div className="relative">
          <select
            value={sortBy}
            onChange={(e: any) => setSortBy(e.target.value)}
            className="w-full bg-slate-950 text-slate-300 border border-slate-800 rounded-xl px-3 py-2 text-xs focus:outline-none focus:ring-2 focus:ring-emerald-500/20 focus:border-emerald-500/80 appearance-none cursor-pointer"
          >
            <option value="date-desc">{t('tx_list_sort_newest')}</option>
            <option value="date-asc">{t('tx_list_sort_oldest')}</option>
            <option value="amount-desc">{t('tx_list_sort_highest')}</option>
            <option value="amount-asc">{t('tx_list_sort_lowest')}</option>
          </select>
        </div>
      </div>

      {/* Transactions Container */}
      <div className="overflow-x-auto">
        {viewMode === 'list' ? (
          Object.keys(groupedTransactions).length > 0 ? (
            <div className="space-y-6">
              {Object.entries(groupedTransactions).map(([month, monthTransactions]) => (
                <div key={month}>
                  <h4 className="text-sm font-bold text-emerald-500 mb-3 border-b border-slate-800/60 pb-2 capitalize">
                    {month}
                  </h4>
                  <table className="w-full text-left border-collapse">
                    <thead>
                      <tr className="border-b border-slate-800 text-[11px] text-slate-400 uppercase font-bold tracking-wider">
                        <th className="pb-3 pl-2">Tranzakció / Kategória</th>
                        <th className="pb-3 hidden md:table-cell">Dátum</th>
                        <th className="pb-3 hidden sm:table-cell">Fizetés módja</th>
                        <th className="pb-3 text-right">Összeg</th>
                        <th className="pb-3 pr-2 text-right">Művelet</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-slate-800/60">
                      {(monthTransactions as Transaction[]).map((tx) => {
                        const catObj = categories.find((c) => c.name === tx.category) || {
                          name: tx.category,
                          icon: 'DollarSign',
                          color: '#6b7280',
                        };
                        return (
                          <tr key={tx.id} className="group hover:bg-slate-800/20 transition-colors">
                            {/* Item and category */}
                            <td className="py-3.5 pl-2">
                              <div className="flex items-center gap-3">
                                <div
                                  className="w-9 h-9 rounded-xl flex items-center justify-center flex-shrink-0 bg-slate-950 border border-slate-800"
                                  style={{ color: catObj.color }}
                                >
                                  <LucideIcon name={catObj.icon} size={16} />
                                </div>
                                <div className="min-w-0">
                                  <p className="font-bold text-slate-100 text-sm truncate">{tx.description}</p>
                                  <span className="text-[10px] text-slate-400 font-medium bg-slate-950 border border-slate-800/80 px-2 py-0.5 rounded-full mt-1 inline-block">
                                    {tx.category}
                                  </span>
                                </div>
                              </div>
                            </td>

                            {/* Date */}
                            <td className="py-3.5 hidden md:table-cell text-xs font-mono text-slate-400">
                              <div className="flex items-center gap-1.5">
                                <Calendar size={12} className="text-slate-500" />
                                {tx.date}
                              </div>
                            </td>

                            {/* Payment Method / Notes */}
                            <td className="py-3.5 hidden sm:table-cell text-xs text-slate-400 max-w-xs">
                              <div className="flex flex-col gap-1">
                                  {tx.type === 'expense' && tx.paymentMethod && (
                                    <div className="flex items-center gap-1.5" title={getPaymentName(tx.paymentMethod)}>
                                      {getPaymentIcon(tx.paymentMethod)}
                                      <span className="truncate">{getPaymentName(tx.paymentMethod)}</span>
                                    </div>
                                  )}
                                  {tx.notes && (
                                    <div className="flex items-center gap-1.5">
                                      <FileText size={12} className="text-slate-500" />
                                      <span className="truncate">{tx.notes}</span>
                                    </div>
                                  )}
                                  {!tx.paymentMethod && !tx.notes && (
                                      <span className="text-slate-600 font-mono">-</span>
                                  )}
                              </div>
                            </td>

                            {/* Amount */}
                            <td className="py-3.5 text-right font-mono text-sm font-bold">
                              <span className={tx.type === 'income' ? 'text-emerald-400' : 'text-rose-400'}>
                                {tx.type === 'income' ? '+' : '-'}
                                {formatCurrency(tx.amount)}
                              </span>
                            </td>

                            {/* Delete action */}
                            <td className="py-3.5 pr-2 text-right">
                              <button
                                onClick={() => onDeleteTransaction(tx.id)}
                                className="text-slate-500 hover:text-rose-400 p-1.5 rounded-lg hover:bg-rose-500/10 transition-all opacity-0 group-hover:opacity-100 focus:opacity-100"
                                title="Törlés"
                              >
                                <Trash2 size={14} />
                              </button>
                            </td>
                          </tr>
                        );
                      })}
                    </tbody>
                  </table>
                </div>
              ))}
            </div>
          ) : (
            <div className="text-center py-12 flex flex-col items-center justify-center">
              <Filter size={32} className="text-slate-700 mb-2" />
              <p className="text-sm text-slate-400 font-medium">{t('tx_list_no_tx')}</p>
              <p className="text-xs text-slate-500 mt-1">{t('tx_list_no_tx_desc')}</p>
            </div>
          )
        ) : (
          <div className="w-full overflow-x-auto">
            <table className="w-full text-left border-collapse min-w-max">
              <thead>
                <tr className="border-b border-slate-800 text-[11px] text-slate-400 uppercase font-bold tracking-wider">
                  <th className="p-3 sticky left-0 bg-slate-900 z-10 w-48 shadow-[inset_-1px_0_0_rgba(255,255,255,0.05)]">Kategória</th>
                  {tableMonths.map(month => (
                    <th key={month} className="p-3 text-center w-40">{month}</th>
                  ))}
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-800/60">
                {categories.map(cat => {
                  return (
                    <tr key={cat.name} className="hover:bg-slate-800/20 transition-colors">
                      <td className="p-3 sticky left-0 bg-slate-900 z-10 w-48 shadow-[inset_-1px_0_0_rgba(255,255,255,0.05)]">
                        <div className="flex items-center gap-2">
                          <span className="p-1 rounded bg-slate-950 flex items-center justify-center border border-slate-800" style={{ color: cat.color }}>
                            <LucideIcon name={cat.icon} size={14} />
                          </span>
                          <span className="font-medium text-sm text-slate-200 truncate">{cat.name}</span>
                        </div>
                      </td>
                      {tableMonths.map(month => {
                        const cellTxs = tableData[cat.name]?.[month] || [];
                        const dateToPreFill = month === new Date().toISOString().substring(0, 7) ? new Date().toISOString().split('T')[0] : `${month}-01`;
                        return (
                          <td key={month} className="p-2 border-l border-slate-800/30 align-top">
                            <div className="flex flex-col gap-1 min-h-[40px] relative group/cell">
                              {cellTxs.map(tx => (
                                <div key={tx.id} className="bg-slate-950/50 p-1.5 rounded-lg border border-slate-800/50 text-[11px] flex justify-between items-center group/tx">
                                  <span className="truncate flex-1 text-slate-300" title={tx.description}>{tx.description}</span>
                                  <span className={`font-mono font-bold ml-2 shrink-0 ${tx.type === 'income' ? 'text-emerald-400' : 'text-rose-400'}`}>
                                    {formatCurrency(tx.amount)}
                                  </span>
                                  <button
                                    onClick={() => onDeleteTransaction(tx.id)}
                                    className="ml-1 text-slate-500 hover:text-rose-400 p-0.5 rounded transition-all opacity-0 group-hover/tx:opacity-100"
                                    title="Törlés"
                                  >
                                    <Trash2 size={12} />
                                  </button>
                                </div>
                              ))}
                              {onAddTransaction && (
                                <button
                                  onClick={() => onAddTransaction(cat.name, dateToPreFill)}
                                  className="mt-1 w-full flex items-center justify-center py-1 text-slate-500 hover:text-emerald-400 hover:bg-emerald-500/10 rounded border border-dashed border-slate-700 hover:border-emerald-500/30 transition-all opacity-0 group-hover/cell:opacity-100 text-[10px]"
                                >
                                  + Új tétel
                                </button>
                              )}
                            </div>
                          </td>
                        );
                      })}
                    </tr>
                  )
                })}
              </tbody>
            </table>
          </div>
        )}
      </div>
    </div>
  );
};
