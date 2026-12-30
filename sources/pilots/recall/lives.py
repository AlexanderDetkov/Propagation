import random,collections,numpy as np
from api import *
P=[l.rsplit(' ',2) for l in """Leonardo da Vinci 1452 1519
Michelangelo 1475 1564
Martin Luther 1483 1546
Henry VIII 1491 1547
Nicolaus Copernicus 1473 1543
Raphael 1483 1520
Elizabeth I 1533 1603
William Shakespeare 1564 1616
Miguel de Cervantes 1547 1616
Galileo Galilei 1564 1642
Johannes Kepler 1571 1630
Francis Bacon 1561 1626
Caravaggio 1571 1610
Peter Paul Rubens 1577 1640
René Descartes 1596 1650
Rembrandt 1606 1669
John Milton 1608 1674
Molière 1622 1673
Blaise Pascal 1623 1662
Baruch Spinoza 1632 1677
Johannes Vermeer 1632 1675
John Locke 1632 1704
Louis XIV 1638 1715
Isaac Newton 1643 1727
Gottfried Wilhelm Leibniz 1646 1716
Jonathan Swift 1667 1745
Antonio Vivaldi 1678 1741
Johann Sebastian Bach 1685 1750
George Frideric Handel 1685 1759
Voltaire 1694 1778
Benjamin Franklin 1706 1790
Leonhard Euler 1707 1783
David Hume 1711 1776
Jean-Jacques Rousseau 1712 1778
Frederick the Great 1712 1786
Adam Smith 1723 1790
Immanuel Kant 1724 1804
Catherine the Great 1729 1796
Joseph Haydn 1732 1809
George Washington 1732 1799
James Watt 1736 1819
Thomas Jefferson 1743 1826
Francisco Goya 1746 1828
Johann Wolfgang von Goethe 1749 1832
Marie Antoinette 1755 1793
Wolfgang Amadeus Mozart 1756 1791
Maximilien Robespierre 1758 1794
Friedrich Schiller 1759 1805
Napoleon Bonaparte 1769 1821
Ludwig van Beethoven 1770 1827
Jane Austen 1775 1817
Carl Friedrich Gauss 1777 1855
Simón Bolívar 1783 1830
Lord Byron 1788 1824
Arthur Schopenhauer 1788 1860
Michael Faraday 1791 1867
Mary Shelley 1797 1851
Franz Schubert 1797 1828
Alexander Pushkin 1799 1837
Honoré de Balzac 1799 1850
Victor Hugo 1802 1885
Abraham Lincoln 1809 1865
Charles Darwin 1809 1882
Edgar Allan Poe 1809 1849
Frédéric Chopin 1810 1849
Franz Liszt 1811 1886
Charles Dickens 1812 1870
Richard Wagner 1813 1883
Søren Kierkegaard 1813 1855
Ada Lovelace 1815 1852
Charlotte Brontë 1816 1855
Karl Marx 1818 1883
Queen Victoria 1819 1901
Fyodor Dostoevsky 1821 1881
Leo Tolstoy 1828 1910
Emily Dickinson 1830 1886
James Clerk Maxwell 1831 1879
Johannes Brahms 1833 1897
Mark Twain 1835 1910
Claude Monet 1840 1926
Pyotr Ilyich Tchaikovsky 1840 1893
Friedrich Nietzsche 1844 1900
Thomas Edison 1847 1931
Vincent van Gogh 1853 1890
Oscar Wilde 1854 1900
Sigmund Freud 1856 1939
Nikola Tesla 1856 1943
Anton Chekhov 1860 1904
Claude Debussy 1862 1918
Henry Ford 1863 1947
Marie Curie 1867 1934
Mahatma Gandhi 1869 1948
Vladimir Lenin 1870 1924
Marcel Proust 1871 1922
Winston Churchill 1874 1965
Albert Einstein 1879 1955
Pablo Picasso 1881 1973
Virginia Woolf 1882 1941
Franz Kafka 1883 1924
Niels Bohr 1885 1962
Charlie Chaplin 1889 1977
Ernest Hemingway 1899 1961
George Orwell 1903 1950
Frida Kahlo 1907 1954
Alan Turing 1912 1954
John F. Kennedy 1917 1963
Marilyn Monroe 1926 1962
Martin Luther King Jr. 1929 1968
Elvis Presley 1935 1977""".split('\n')]
P=[(n,int(b),int(d)) for n,b,d in P]
yr='root ::= [12] [0-9] [0-9] [0-9]'
r=run([dict(n=n,y=y,w=w,g=yr,prompt=f'In what year {w}? Reply with only the year.') for n,b,d in P for y,w in((b,f'was {n} born'),(d,f'did {n} die'))],'recall.jsonl')
bad={z['n'] for z in r if z['a'] is None or abs(int(z['a'])-z['y'])>1};print('years known by DeepSeek:',sum(z['a'] is not None and abs(int(z['a'])-z['y'])<=1 for z in r),'of',len(r),'| dropped',bad)
P=[p for p in P if p[0] not in bad];ov=lambda p,q:min(p[2],q[2])-max(p[1],q[1]);mid=lambda p:(p[1]+p[2])/2
R=random.Random(5);T=[];near=collections.defaultdict(list)
for n in range(1,7):
    c=0;tries=0
    while c<300:
        tries+=1;y=R.randint(1510,1950);al=[p for p in P if p[1]<=y<=p[2]]
        if len(al)<n:continue
        G=R.sample(al,n);rest=[p for p in P if p not in G]
        if any(ov(a,b)<3 for a in G for b in G if a!=b):continue
        good=[p for p in rest if all(ov(p,g)>=3 for g in G)];wrong=[p for p in rest if sum(ov(p,g)>=3 for g in G)==n-1 and sum(-40<=ov(p,g)<=-3 for g in G)==1]
        if not good or not wrong:continue
        a,b=R.choice(good),R.choice(wrong);m=np.mean([mid(g) for g in G]);cl=abs(mid(a)-m)<abs(mid(b)-m)
        if cl!=(c%2==0) and tries<200000:continue      # the option nearer in time is right only half the time
        near[n].append(cl);T.append((n,c,G,a,b));c+=1
join=lambda v:v[0] if len(v)==1 else ', '.join(v[:-1])+' and '+v[-1]
X=[]
for i,(n,c,G,a,b) in enumerate(T):
    o=[a,b] if R.random()<.5 else [b,a]
    fill=R.sample([p for p in P if p not in G+[a,b]],18-n-2);A=G+[a,b]+fill;nm=dict(zip([p[0] for p in A],R.sample(NAMES,18)));order=A[:];R.shuffle(order)
    for arm,f in(('memory',lambda z:z),('prompt',lambda z:nm[z])):
        facts='' if arm=='memory' else ' '.join(f'{nm[p[0]]} lived from {p[1]} to {p[2]}.' for p in order)+'\n\n'
        q=f"Who was alive at the same time as {join([f(g[0]) for g in G])}: {f(o[0][0])} or {f(o[1][0])}? Reply with only the name."
        X.append(dict(arm=arm,n=n,gold=f(a[0]),first=f(o[0][0]),prompt=facts+q,g='root ::= "%s" | "%s"'%(f(o[0][0]),f(o[1][0]))))
r=run(X,'lives.jsonl');rng=np.random.default_rng(0)
print('nearer-in-time option is right:',{n:round(np.mean(v),2) for n,v in near.items()});print(X[600*2]['prompt'],'->',X[600*2]['gold']);print(X[601*2]['prompt'],'->',X[601*2]['gold'])
for arm in('prompt','memory'):
    print(arm,[('%.0f [%.0f,%.0f]'%((lambda v:(100*v.mean(),*(100*np.quantile(v[rng.integers(0,300,(3000,300))].mean(1),[.025,.975]))))(np.array([z['a']==z['gold'] for z in r if z['arm']==arm and z['n']==n],float)))) for n in range(1,7)])
