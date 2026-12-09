/* ************************************************************************** */
/*                                                                            */
/*                                                        :::      ::::::::   */
/*   push_swap.h                                        :+:      :+:    :+:   */
/*                                                    +:+ +:+         +:+     */
/*   By: lubatist <lubatist@student.42.fr>          +#+  +:+       +#+        */
/*                                                +#+#+#+#+#+   +#+           */
/*   Created: 2026/12/09 11:05:57 by lubatist          #+#    #+#             */
/*   Updated: 2026/12/09 12:08:40 by lubatist         ###   ########.fr       */
/*                                                                            */
/* ************************************************************************** */

#ifndef PUSH_SWAP_H
# define PUSH_SWAP_H

# include <limits.h>
# include <stddef.h>
# include <stdlib.h>
# include <unistd.h>

typedef enum e_op
{
	OP_NONE,
	SA,
	SB,
	SS,
	PA,
	PB,
	RA,
	RB,
	RR,
	RRA,
	RRB,
	RRR
	
}	t_op;

typedef enum e_mode
{
	MODE_ADAPTATIVE,
	MODE_SIMPLE,
	MODE_MEDIUM,
	MODE_COMPLEX
}	t_mode;

typedef struct s_stack
{
	int	*data;
	int	cap;
	int	head;
	int	size;
}	t_stack;

typedef struct s_ops
{
	t_op	*items;
	int	count;
	int	cap;
}	t_ops;

typedef struct s_ctx
{
	t_stack	a;
	t_stack	b;
	t_ops	ops;
}	t_ctx;

typedef struct s_opts
{
	int		*nums;
	int		count;
	t_mode	mode;
	int		bench;
}	t_opts;

typedef struct s_res
{
	t_ctx		ctx;
	const char	*strategy_name;
	const char	*complexity;
	double		disorder;
}	t_res;

size_t	ft_strlen(const char *s);
int		ft_isdigit(int c);
void	ft_putnbr_fd(int n, int fd);
int		ft_strcmp(char *s1, char *s2);
size_t	ft_strlen(const char *s);
void	ft_putchar_fd(char c, int fd);

int	stack_push(t_stack *s, int val);
int	stack_at(const t_stack *s, int idx);
int	stack_init(t_stack *s, int cap_elems);
void	stack_free(t_stack *s);
int	stack_pop(t_stack *s, int *out);

# endif