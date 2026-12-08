/* ============================= */
/* 1. IMPORT DATE DIN CSV */
/* ============================= */

proc import datafile="lidl_food_waste_dataset.csv"
    out=lidl_data
    dbms=csv
    replace;
    guessingrows=max;
run;
/* Importă CSV în tabelul SAS 'lidl_data'. 'replace' suprascrie tabelul dacă există. */
/* 'guessingrows=max' forțează SAS să inspecteze toate rândurile pentru a determina tipurile coloanelor. */


/* ============================= */
/* 2. CREARE FORMAT CUSTOM */
/* ============================= */

proc format;
    value waste_level
        low - 20 = "Low Waste"
        21 - 50 = "Medium Waste"
        51 - high = "High Waste";
run;
/* Creează un format numit 'waste_level' pentru a clasifica cantitățile în low/medium/high. */


/* ============================= */
/* 3. DATA CLEANING */
/* ============================= */

data lidl_clean;
    set lidl_data;
    /* copiere date din 'lidl_data' în noul dataset 'lidl_clean' */

    /* eliminare valori lipsă: dacă 'quantity_wasted' e missing, se șterge rândul */
    if missing(quantity_wasted) then delete;

    /* eliminare outliers: exemplu prag 500 (tunează în funcție de date) */
    if quantity_wasted > 500 then delete;

    /* clasificare waste: aplică formatul creat pentru a obține o categorie text */
    waste_category = put(quantity_wasted, waste_level.);
    /* 'waste_category' va conține 'Low Waste', 'Medium Waste' sau 'High Waste' */
run; /* finalizează data step-ul și scrie 'lidl_clean' */


/* ============================= */
/* 4. SUBSET DATE */
/* ============================= */

data romania_data;
    set lidl_clean;
    where country = "Romania";
run;
/* Creează subsetul 'romania_data' conținând doar rândurile unde country = 'Romania'. */


/* ============================= */
/* 5. AGREGARE DATE */
/* ============================= */

proc means data=lidl_clean mean sum max min;
    class product_category;
    var quantity_wasted revenue_loss_eur;
run;
/* Proc Means calculează statistici (mean, sum, max, min) pe 'quantity_wasted' și 'revenue_loss_eur' */
/* grupate pe 'product_category'. 'class' specifică variabila de grupare. */


/* ============================= */
/* 6. COMBINARE DATE (SQL) */
/* ============================= */

proc sql;
    create table waste_summary as
    select country,
           sum(quantity_wasted) as total_waste,
           sum(revenue_loss_eur) as total_loss
    from lidl_clean
    group by country;
quit;
/* Creează tabelul 'waste_summary' cu suma deșeurilor și pierderilor per țară folosind SQL. */


/* ============================= */
/* 7. UTILIZARE ARRAYS */
/* ============================= */

data lidl_array;
    set lidl_clean;

    array vals[3] quantity_stocked quantity_wasted unit_price_eur;

    total = 0;
    do i = 1 to 3;
        total + vals[i];
    end;
run;
/* Demonstrează folosirea unui array SAS 'vals' pentru a itera peste variabile */
/* 'total' devine suma celor 3 variabile pentru fiecare rând. Atenție: semnificația sumei depinde de unități. */


/* ============================= */
/* 8. RAPORTARE */
/* ============================= */

proc print data=waste_summary;
    title "Waste Summary by Country";
run;
title;
/* Afișează tabelul 'waste_summary' în outputul SAS cu titlul specificat. */


/* ============================= */
/* 9. ANALIZA STATISTICA */
/* ============================= */

proc corr data=lidl_clean;
    var quantity_wasted revenue_loss_eur unit_price_eur;
run;
/* Calculează corelațiile între variabilele listate; utile pentru a vedea relații liniare. */


/* ============================= */
/* 10. REGRESIE */
/* ============================= */

proc reg data=lidl_clean;
    model revenue_loss_eur = quantity_wasted quantity_stocked unit_price_eur discount_rate;
run;
quit;
/* Modelează 'revenue_loss_eur' ca funcție liniară de predictorii enumerați. */
/* 'proc reg' oferă coeficienți, p-valori și statistici de diagnostic. */


/* ============================= */
/* 11. GRAFICE */
/* ============================= */

proc sgplot data=lidl_clean;
    vbar product_category / response=quantity_wasted stat=sum;
    title "Waste by Product Category";
run;
title;

/* Desenează un bar chart cu suma 'quantity_wasted' per 'product_category'. 'vbar' vertical bar. */

proc sgplot data=lidl_clean;
    scatter x=quantity_wasted y=revenue_loss_eur;
    title "Waste vs Revenue Loss";
run;
title;
/* Scatter plot pentru a vizualiza relația cantitate risipită vs pierdere venit. */


/* ============================= */
/* 12. CLUSTERING (SAS ML) */
/* ============================= */

proc fastclus data=lidl_clean maxclusters=3 out=clusters;
    var quantity_wasted revenue_loss_eur unit_price_eur;
run;
/* Proc Fastclus aplică K-means-like clustering (rapid) cu max 3 clustere. */
/* Rezultatul este scris în 'clusters' conținând variabila 'cluster'. */


/* ============================= */
/* 13. INTERPRETARE CLUSTERE */
/* ============================= */

proc means data=clusters;
    class cluster;
    var quantity_wasted revenue_loss_eur;
run;
/* Calculează statistici descriptive pe grupurile identificate de clustering (per 'cluster'). */