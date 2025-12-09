import plotly.graph_objects as go
from datetime import date
def make_table(df,type: str, start_date: date | None, end_date: date | None) -> go.Figure:
    fig = go.Figure(
        data=[go.Table(
            header=dict(
                values=list(df.columns),
                align='center',
                fill_color='#247fd4',
                font=dict(color='white', size=18),
                height=30 # reduce header height
            ),
            cells=dict(
                values=[df[col] for col in df.columns],
                align='center',
                fill_color=[['#f8f9fa', '#e9ecef'] * (len(df)//2 + 1)],
                font=dict(  color='black', size=16),
                height=30
            )
        )]
    )
    if type == "b":
        title = "Booking Report"
    else:
        title = "Delivery Report"
    if start_date and end_date:
        if start_date == end_date:
            title = title + f" - {start_date.strftime("%d-%m-%Y")}"
        else:
            title = title + f" - {start_date.strftime("%d-%m-%Y")} to {end_date.strftime("%d-%m-%Y")}"

    # Remove extra space around the table
    fig.update_layout(
        margin=dict(l=0, r=0, t=25, b=0),
        height=150 + len(df) * 30,
        title_text=title,
        title_y=1                                                            
    )
    return fig